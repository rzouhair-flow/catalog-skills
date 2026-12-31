"""Offline tests for website-URL product discovery."""

from __future__ import annotations

import httpx

from catalog_skills.site_scrape import discover_product_urls, filter_product_urls

ROBOTS = """User-agent: *
Disallow: /products/secret
Crawl-delay: 10
Sitemap: https://shop.example.com/sitemap_index.xml
"""
INDEX = """<sitemapindex><sitemap><loc>https://shop.example.com/pages.xml</loc></sitemap>
<sitemap><loc>https://shop.example.com/product-sitemap.xml</loc></sitemap></sitemapindex>"""
PRODUCTS = """<urlset>
<url><loc>https://shop.example.com/products/acme-lamp-a1</loc></url>
<url><loc>https://shop.example.com/products/other-brand-b2</loc></url>
<url><loc>https://shop.example.com/products/secret-x</loc></url>
<url><loc>https://shop.example.com/products/acme-sheet.pdf</loc></url>
</urlset>"""
PAGES = "<urlset><url><loc>https://shop.example.com/about</loc></url></urlset>"


def _handler(request: httpx.Request) -> httpx.Response:
    if request.url.host == "brand.example.com":
        return httpx.Response(301, headers={"location": "https://shop.example.com/"})
    path = request.url.path
    body = {
        "/robots.txt": ROBOTS,
        "/sitemap_index.xml": INDEX,
        "/product-sitemap.xml": PRODUCTS,
        "/pages.xml": PAGES,
        "/": "<html>home</html>",
    }.get(path)
    return httpx.Response(200, text=body) if body is not None else httpx.Response(404)


async def test_discovery_follows_redirect_robots_sitemaps_and_brand_filter() -> None:
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(_handler), follow_redirects=True
    ) as client:
        found = await discover_product_urls(
            "brand.example.com", include="acme", max_urls=10, client=client
        )
    assert found["origin"] == "https://shop.example.com"
    assert found["source"] == "sitemap"
    assert found["crawl_delay"] == 0.0
    assert found["urls"] == ["https://shop.example.com/products/acme-lamp-a1"]


def test_filter_prefers_product_paths_and_falls_back_to_all_pages() -> None:
    urls = ["https://x.com/products/a", "https://x.com/blog/b", "https://x.com/c"]
    assert filter_product_urls(urls) == (["https://x.com/products/a"], "product_path")
    assert filter_product_urls(["https://x.com/c"]) == (["https://x.com/c"], "all_pages")


async def test_link_crawl_when_no_sitemap_and_product_row_filter() -> None:
    from catalog_skills.site_scrape import is_product_row

    home = '<a href="/lighting">Lighting</a><a href="/about">About</a>'
    cat = '<a href="/product/X15-150TW">X15</a><a href="/product/BLEDR18N?x=1">B</a>'

    def handler(request: httpx.Request) -> httpx.Response:
        pages = {"/": home, "/lighting": cat, "/robots.txt": "User-agent: *\nAllow: /\n"}
        body = pages.get(request.url.path)
        return (
            httpx.Response(200, text=body, headers={"content-type": "text/html"})
            if (body is not None)
            else httpx.Response(404)
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        found = await discover_product_urls("https://rab.example.com", client=client)
    assert found["source"] == "link_crawl"
    assert found["urls"] == [
        "https://rab.example.com/product/X15-150TW",
        "https://rab.example.com/product/BLEDR18N",
    ]
    assert is_product_row({"fetched": True, "sku": "X15"})
    assert not is_product_row({"fetched": True, "specifications": {"a": 1}})


def test_all_pages_mode_puts_model_number_slugs_first() -> None:
    urls, how = filter_product_urls(
        ["https://h.com/feed-bins", "https://h.com/lb-white-tradesman-170-igniter"]
    )
    assert how == "all_pages"
    assert urls[0].endswith("170-igniter")


async def test_discovery_reports_the_status_it_got_and_blocked() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403 if request.url.path != "/robots.txt" else 200, text="")

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        found = await discover_product_urls("https://blocked.example.com", client=client)
    assert found["urls"] == [] and found["blocked"] is True
    assert found["http_status"] == {"home": 403, "robots": 200, "sitemap": 403}


async def test_sitemap_hints_ignore_disallow_and_delay() -> None:
    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as client:
        found = await discover_product_urls("https://shop.example.com", client=client)
    assert "https://shop.example.com/products/secret-x" in found["urls"]
    assert found["crawl_delay"] == 0


async def test_sibling_sitemaps_overlap():
    import asyncio
    from catalog_skills.site_scrape import _sitemap_urls

    ready = asyncio.Event()
    pending = set()

    async def respond(request):
        pending.add(request.url.path)
        if len(pending) == 2:
            ready.set()
        await asyncio.wait_for(ready.wait(), 1)
        return httpx.Response(200, text=f"<loc>https://shop.example.com{request.url.path}/p</loc>")

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        urls = await _sitemap_urls(client, ["https://shop.example.com/a", "https://shop.example.com/b"])
    assert urls == ["https://shop.example.com/a/p", "https://shop.example.com/b/p"]


async def test_inventory_continues_past_the_old_sitemap_and_pagination_limits():
    from catalog_skills.site_scrape import _shopify_urls, _sitemap_urls

    def respond(request):
        if request.url.path == "/products.json":
            page = min(55, int(request.url.params["page"]))
            return httpx.Response(200, json={"products": [{"handle": f"lamp-{page}"}]})
        return httpx.Response(200, text=f"<loc>https://shop.example.com{request.url.path}/p</loc>")

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        origin = "https://shop.example.com"
        assert len(await _shopify_urls(client, origin, 100)) == 55
        assert len(await _sitemap_urls(client, [f"{origin}/{n}" for n in range(51)])) == 51
