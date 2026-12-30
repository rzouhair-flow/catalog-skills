"""Scrape a manufacturer from its website URL: robots -> product URL discovery -> extraction.

Discovery order, cheapest and most complete first: Shopify `products.json`, WooCommerce
Store API, then sitemaps (index -> child sitemaps -> `<loc>` URLs). robots.txt rules and
crawl-delay are always honoured.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx

from .catalog_ops import _DEFAULT_HEADERS, _normalize_origin, fetch_and_extract_pages
from .domain_memory import DomainMemory
from .playwright_fetch import PlaywrightHtmlFetcher
from .product_sample import product_sample

_PRODUCT_PATH_RE = re.compile(
    r"/(products?|p|item|items|sku|part|parts|catalog|shop|store)/", re.IGNORECASE
)
_SKIP_PATH_RE = re.compile(
    r"/(blog|news|press|careers?|jobs|about|contact|privacy|terms|cart|account|login|"
    r"search|tag|author|events?|videos?)(/|$)|\.(pdf|jpe?g|png|gif|webp|svg|ico|css|js|woff2?|ttf|eot|zip|docx?|xlsx?)$",
    re.IGNORECASE,
)
_LOC_RE = re.compile(r"<loc>\s*(.*?)\s*</loc>", re.IGNORECASE | re.DOTALL)
MAX_CRAWL_DELAY = 15.0
BLOCKED = {401, 403, 429}


async def _robots(http: httpx.AsyncClient, origin: str, status: dict[str, int] | None = None
                  ) -> tuple[RobotFileParser, list[str]]:
    rp = RobotFileParser()
    sitemaps: list[str] = []
    try:
        r = await http.get(f"{origin}/robots.txt")
        lines = r.text.splitlines() if r.is_success else []
        if status is not None:
            status["robots"] = r.status_code
    except httpx.HTTPError:
        lines = []
    rp.parse(lines)
    for line in lines:
        if line.lower().startswith("sitemap:"):
            sitemaps.append(line.split(":", 1)[1].strip())
    return rp, sitemaps


async def _shopify_urls(http: httpx.AsyncClient, origin: str, limit: int) -> list[str]:
    urls: list[str] = []
    for page in range(1, 50):
        try:
            r = await http.get(f"{origin}/products.json", params={"limit": 250, "page": page})
            items = r.json().get("products") if r.is_success else None
        except (httpx.HTTPError, ValueError, AttributeError):
            items = None
        if not items:
            break
        urls += [f"{origin}/products/{p['handle']}" for p in items if p.get("handle")]
        if len(urls) >= limit:
            break
    return urls


async def _woo_urls(http: httpx.AsyncClient, origin: str, limit: int) -> list[str]:
    urls: list[str] = []
    for page in range(1, 50):
        try:
            r = await http.get(
                f"{origin}/wp-json/wc/store/v1/products", params={"per_page": 100, "page": page}
            )
            items = r.json() if r.is_success else None
        except (httpx.HTTPError, ValueError):
            items = None
        if not isinstance(items, list) or not items:
            break
        urls += [p["permalink"] for p in items if isinstance(p, dict) and p.get("permalink")]
        if len(urls) >= limit:
            break
    return urls


async def _sitemap_urls(
    http: httpx.AsyncClient, roots: list[str], *, max_sitemaps: int = 40,
    status: dict[str, int] | None = None,
) -> list[str]:
    """Walk sitemap indexes breadth-first, preferring child sitemaps that name products."""
    queue = list(dict.fromkeys(roots))
    seen: set[str] = set()
    pages: list[str] = []
    while queue and len(seen) < max_sitemaps:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        try:
            r = await http.get(sm)
        except httpx.HTTPError:
            continue
        if status is not None and "sitemap" not in status:
            status["sitemap"] = r.status_code  # the first sitemap asked for
        if not r.is_success:
            continue
        locs = [loc.replace("&amp;", "&") for loc in _LOC_RE.findall(r.text)]
        if "<sitemapindex" in r.text[:2000].lower():
            children = sorted(locs, key=lambda u: "product" not in u.lower())
            queue = children + queue
        else:
            pages += locs
    return list(dict.fromkeys(pages))


_LISTING_RE = re.compile(r"product|catalog|shop|categor|collection", re.IGNORECASE)
_HREF_RE = re.compile(r"""href=["']([^"'#]+)["']""", re.IGNORECASE)


async def _crawl_links(
    http: httpx.AsyncClient,
    origin: str,
    robots: RobotFileParser,
    *,
    include: str | None,
    delay: float,
    max_pages: int = 30,
    want: int = 50,
    render: Any = None,
) -> list[str]:
    """No sitemap: walk same-host pages from the home page, collecting product links."""
    host = urlsplit(origin).hostname
    # Listing pages are visited first, in found order; seed the usual ones (often unlinked).
    listings = [f"{origin}/{p}" for p in ("products", "shop", "catalog", "collections/all")]
    queue, seen, products = [origin + "/"], set(), []
    while (listings or queue) and len(seen) < max_pages and len(products) < want:
        page = (listings or queue).pop(0)
        if page in seen or not robots.can_fetch("*", page):
            continue
        seen.add(page)
        if delay and len(seen) > 1:
            await asyncio.sleep(delay)
        try:
            if render is not None:  # JS-built navigation (e.g. RAB): read the rendered DOM
                base, html = await render(page)
            else:
                r = await http.get(page)
                if not r.is_success or "html" not in r.headers.get("content-type", "html"):
                    continue
                base, html = str(r.url), r.text
        except Exception:
            continue
        for href in _HREF_RE.findall(html):
            if "{{" in href or "${" in href:  # unrendered template placeholder
                continue
            link = urljoin(base, href.strip()).split("?")[0]
            if urlsplit(link).hostname != host or _SKIP_PATH_RE.search(urlsplit(link).path):
                continue
            is_product = (
                re.search(include, link, re.IGNORECASE)
                if include
                else _PRODUCT_PATH_RE.search(urlsplit(link).path + "/")
            )
            if is_product:
                products.append(link)
            elif link not in seen:
                # Listing pages first: they are where product links live.
                (listings if _LISTING_RE.search(urlsplit(link).path) else queue).append(link)
    return list(dict.fromkeys(products))


def filter_product_urls(
    urls: list[str],
    *,
    include: str | None = None,
    exclude: str | None = None,
    robots: RobotFileParser | None = None,
) -> tuple[list[str], str]:
    """Keep likely product pages; `include` (regex) overrides the path heuristic."""
    kept = [u for u in urls if not _SKIP_PATH_RE.search(urlsplit(u).path)]
    if exclude:
        kept = [u for u in kept if not re.search(exclude, u, re.IGNORECASE)]
    if robots is not None:
        kept = [u for u in kept if robots.can_fetch("*", u)]
    if include:
        return [u for u in kept if re.search(include, u, re.IGNORECASE)], "include_regex"
    product_like = [u for u in kept if _PRODUCT_PATH_RE.search(urlsplit(u).path + "/")]
    if product_like:
        return product_like, "product_path"

    # Flat URLs: product slugs tend to carry model numbers and be long; try those first.
    def _score(u: str) -> tuple[bool, int]:
        slug = urlsplit(u).path.rstrip("/").rsplit("/", 1)[-1]
        return (not re.search(r"\d", slug), -len(slug))

    return sorted(kept, key=_score), "all_pages"


async def discover_product_urls(
    site_url: str,
    *,
    include: str | None = None,
    exclude: str | None = None,
    max_urls: int = 50,
    client: httpx.AsyncClient | None = None,
    browser_crawl: bool = False,
) -> dict[str, Any]:
    http = client or httpx.AsyncClient(
        headers=_DEFAULT_HEADERS, timeout=20.0, follow_redirects=True
    )
    # HTTP status the engine itself got (not a curl probe): a 0-URL result on a host that
    # answered 401/403/429 is blocked, never "nothing found"
    status: dict[str, int] = {}

    def _blocked() -> dict[str, Any]:
        return {"http_status": status, "blocked": any(s in BLOCKED for s in status.values())}

    try:
        origin = _normalize_origin(site_url)
        try:  # follow brand redirects (e.g. carlon.com -> electrification.us.abb.com)
            home = await http.get(origin)
            status["home"] = home.status_code
            origin = _normalize_origin(str(home.url))
        except httpx.HTTPError:
            pass
        rp, robot_sitemaps = await _robots(http, origin, status)
        delay = min(float(rp.crawl_delay("*") or 0.0), MAX_CRAWL_DELAY)
        if not rp.can_fetch("*", f"{origin}/"):
            return {
                "origin": origin,
                "source": "robots_disallow_all",
                "urls": [],
                "crawl_delay": delay,
                **_blocked(),
            }

        source, found = "shopify", await _shopify_urls(http, origin, max_urls)
        if not found:
            source, found = "woocommerce", await _woo_urls(http, origin, max_urls)
        if not found:
            roots = robot_sitemaps or [f"{origin}/sitemap.xml", f"{origin}/sitemap_index.xml"]
            source, found = "sitemap", await _sitemap_urls(http, roots, status=status)
        if not found:
            source = "link_crawl"
            found = await _crawl_links(
                http, origin, rp, include=include, delay=delay, want=max_urls
            )
        urls, how = filter_product_urls(found, include=include, exclude=exclude, robots=rp)
        if len(urls) < min(5, max_urls) and browser_crawl:
            # Too few product links in plain HTML: navigation is likely built in JavaScript.
            async with PlaywrightHtmlFetcher() as browser:

                async def _render(url: str) -> tuple[str, str]:
                    return await browser.fetch_html(url, wait_seconds=3.0)

                rendered = await _crawl_links(
                    http,
                    origin,
                    rp,
                    include=include,
                    delay=delay,
                    want=max_urls,
                    max_pages=20,
                    render=_render,
                )
            if rendered:
                source, found = "browser_crawl", rendered
                urls, how = filter_product_urls(found, include=include, exclude=exclude, robots=rp)
        return {
            "origin": origin,
            "source": source,
            "filter": how,
            "candidates": len(found),
            "crawl_delay": delay,
            **_blocked(),
            "urls": urls[:max_urls],
        }
    finally:
        if client is None:
            await http.aclose()


def is_product_row(row: dict[str, Any]) -> bool:
    """Flat-URL sites mix category and info pages into the sitemap; keep real products."""
    return bool(row.get("fetched")) and bool(
        row.get("sku") or row.get("json_ld_products") or len(row.get("specifications") or {}) >= 3
    )


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    fetched = [r for r in rows if r.get("fetched")]
    transports: dict[str, int] = {}
    for r in rows:
        t = str(r.get("transport"))
        transports[t] = transports.get(t, 0) + 1
    return {
        "pages": len(rows),
        "fetched": len(fetched),
        "with_sku": sum(1 for r in fetched if r.get("sku")),
        "with_name": sum(1 for r in fetched if r.get("product_name")),
        "with_image": sum(1 for r in fetched if r.get("image_url") or r.get("og_image")),
        "with_spec_sheet": sum(1 for r in fetched if r.get("spec_sheet_url")),
        "with_5plus_specs": sum(1 for r in fetched if len(r.get("specifications") or {}) >= 5),
        "transports": transports,
        "errors": sorted({str(r.get("error")) for r in rows if r.get("error")})[:8],
    }


async def _run(args: argparse.Namespace) -> int:
    args.run_dir.mkdir(parents=True, exist_ok=True)
    found = await discover_product_urls(
        args.url,
        include=args.include,
        exclude=args.exclude,
        max_urls=args.max_products or sys.maxsize,
        browser_crawl=args.playwright_fallback,
    )
    urls = found["urls"]
    if args.max_products is None:
        urls = product_sample(urls)
        found["sample_urls"] = urls
    (args.run_dir / "discovered.json").write_text(json.dumps(found, indent=2), encoding="utf-8")
    if args.discover_only or not found["urls"]:
        print(
            json.dumps(
                {k: v for k, v in found.items() if k not in ("urls", "sample_urls")}
                | {"urls_found": len(found["urls"]), "selected": len(urls), "sample": urls[:5]},
                indent=2,
            )
        )
        return 0 if found["urls"] and not found.get("blocked") else 2

    rows = await fetch_and_extract_pages(
        urls,
        concurrency_per_host=1 if found["crawl_delay"] else 2,
        min_host_interval=found["crawl_delay"],
        fetch_primary_pdf=args.fetch_pdf,
        proxy=args.proxy,
        playwright_fallback=args.playwright_fallback,
        domain_memory=DomainMemory(),
    )
    products = [r for r in rows if is_product_row(r)]
    others = [r for r in rows if not is_product_row(r)]
    out = args.run_dir / "extracted.json"
    out.write_text(json.dumps({"products": products}, ensure_ascii=False, indent=2), "utf-8")
    (args.run_dir / "non-product-pages.json").write_text(
        json.dumps({"pages": others}, ensure_ascii=False, indent=2), "utf-8"
    )
    print(
        json.dumps(
            {
                "origin": found["origin"],
                "source": found["source"],
                "filter": found["filter"],
                "crawl_delay": found["crawl_delay"],
                "extracted_file": str(out),
                "product_pages": len(products),
                "non_product_pages": len(others),
                **summarize(products),
            },
            indent=2,
        )
    )
    return 0


def run_scrape_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Scrape a manufacturer starting from its website URL.")
    p.add_argument("--url", required=True, help="Manufacturer website, e.g. https://www.satco.com")
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--include", default=None, help="Regex product URLs must match (e.g. brand)")
    p.add_argument("--exclude", default=None, help="Regex of URLs to drop")
    p.add_argument("--max-products", type=int, help="Run limit, default pilot 10%% up to 200")
    p.add_argument("--fetch-pdf", action="store_true", help="Also parse each primary spec sheet")
    p.add_argument("--proxy", default=None, help="Proxy URL (or CATALOG_HTTP_PROXY)")
    p.add_argument(
        "--playwright-fallback",
        action="store_true",
        help="Use a browser for JS pages and blocks (harness: may open visible Chrome)",
    )
    p.add_argument("--discover-only", action="store_true", help="List product URLs, fetch none")
    args = p.parse_args(argv)
    if args.max_products is not None and args.max_products < 1:
        p.error("--max-products must be positive")
    return asyncio.run(_run(args))
