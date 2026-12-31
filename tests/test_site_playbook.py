import asyncio
import json
import re
from pathlib import Path

import httpx
import pytest

from catalog_skills.site_playbook import agent_tasks, check, missing_instructions, replay_page
from catalog_skills.site_playbook_html import HtmlPlaybookBrowser, SiteCooldown

PAGES = {
    "https://x.com/p/1": {
        "h1": ["Clamp AB-1"],
        "row": ["AB-1"],
        "pdf": ["https://x.com/specsheet/AB-1.pdf"],
    },
    "https://x.com/p/2": {"h1": ["Clamp AB-2"], "row": ["AB-2"], "pdf": []},
}
PB = {
    "site": "https://x.com",
    "navigation": {"instructions": "cards link to /p/"},
    "variants": [
        {
            "name": "single_part",
            "match": {"css": "div.row"},
            "fields": {
                "sku": {
                    "steps": [{"do": "read", "css": "div.row"}],
                    "instructions": "row Catalog Number",
                },
                "spec_sheet": {
                    "steps": [
                        {"do": "click", "css": "#docs"},
                        {"do": "read", "css": "a[href*='/specsheet/']", "attr": "href"},
                    ],
                    "instructions": "tab Resources, link '<code> Specification Sheet'",
                },
            },
        }
    ],
}


class FakeBrowser:
    def __init__(self) -> None:
        self.url = ""

    async def goto(self, url: str) -> None:
        self.url = url

    async def run(self, js: str) -> dict:
        step = json.loads(re.search(r"const step = (.*?);\n", js).group(1))
        page = PAGES[self.url]
        if step["do"] == "click":
            return {"ok": True, "values": []}
        vals = {"div.row": page["row"], "a[href*='/specsheet/']": page["pdf"]}.get(step["css"], [])
        return {"ok": bool(vals), "values": vals, "why": "" if vals else "no match"}


def test_replay_is_deterministic_and_failures_become_agent_tasks() -> None:
    out = asyncio.run(check(PB, list(PAGES), browser=FakeBrowser()))
    rep = out["report"]
    assert rep["variants"]["single_part"]["fields"] == {"sku": "2/2", "spec_sheet": "1/2"}
    tasks = agent_tasks(PB, out["results"])
    assert len(tasks) == 1 and tasks[0]["page"] == "https://x.com/p/2"
    assert "Specification Sheet" in tasks[0]["instructions"]
    assert tasks[0]["trace"] == ["click ok", "read FAIL no match"]


def test_every_field_needs_text_instructions() -> None:
    assert missing_instructions(PB) == []
    bad = json.loads(json.dumps(PB))
    bad["variants"][0]["fields"]["sku"]["instructions"] = ""
    assert missing_instructions(bad) == ["single_part.sku"]


@pytest.mark.parametrize("allow_name_match, expected", [(False, []), (True, ["Reveler"])])
@pytest.mark.asyncio
async def test_category_can_explicitly_match_product_name(
    tmp_path: Path, allow_name_match: bool, expected: list[str],
) -> None:
    url = "https://x.com/p/reveler"
    html = b'<h1>Reveler</h1><nav><a href="/">Home</a><a href="/?category=rw">Reveler</a></nav>'
    fields = {
        "name": {"steps": [{"do": "read", "css": "h1"}]},
        "category": {"steps": [{"do": "read", "css": "nav a", "all": True}],
                     "allow_name_match": allow_name_match},
    }
    playbook = {"variants": [{"name": "product", "fields": fields}]}
    async with httpx.AsyncClient() as client:
        browser = HtmlPlaybookBrowser(client, tmp_path, delay=0)
        browser.fetcher._store(url, ".html", url, 200, html, "text/html")
        page = await replay_page(browser, playbook, url)

    assert page["fields"]["category"] == expected


def test_children_from_parts_table_json() -> None:
    from catalog_skills.site_playbook import children_from_values

    cell = ("<a href='\\/en-us\\/p\\/encab1' class='x'><span>AB1<\\/span>"
            "<span class='icons-wrapper'>x</span></a>")
    rows = json.dumps([{"sku": cell}, {"sku": "<a href='/en-us/p/ab2'><span>AB2</span></a>"}])
    got = children_from_values([rows, "https://x.com/p/9"], "https://x.com/f")
    assert got == [{"code": "AB1", "url": "https://x.com/en-us/p/encab1"},
                   {"code": "AB2", "url": "https://x.com/en-us/p/ab2"},
                   {"code": "", "url": "https://x.com/p/9"}]


def test_variants_kind_is_one_product_not_a_family() -> None:
    pb = json.loads(json.dumps(PB))
    pb["variants"][0]["children_kind"] = "variants"
    pb["variants"][0]["fields"]["children"] = {"steps": [{"do": "read", "css": "div.row",
                                                          "all": True}],
                                               "instructions": "colour swatches"}
    out = asyncio.run(check(pb, ["https://x.com/p/1"], browser=FakeBrowser()))
    assert out["results"][0]["children_kind"] == "variants"



def test_same_click_runs_once_per_page() -> None:
    from catalog_skills.site_playbook import run_steps

    class B:
        n = 0

        async def run(self, js):
            B.n += 1
            return {"ok": True, "values": ["x"]}

    got: dict = {}
    steps = [{"do": "click", "css": "#tab"}, {"do": "read", "css": "a"}]
    asyncio.run(run_steps(B(), steps, got))
    asyncio.run(run_steps(B(), steps, got))
    assert B.n == 3  # click, read, read


@pytest.mark.asyncio
async def test_html_playbook_collects_embedded_sheet_urls_without_opening_files(
    tmp_path: Path,
) -> None:
    requests = []
    url = "https://x.com/p/1"
    sheet = "https://x.com/opaque-file-id"
    html = (
        '<h1>Clamp</h1><resources data-info=\''
        '{"items":[{"title":"Spec Sheets","list":[{"url":"' + sheet + '"}]}]}'
        "'></resources>"
    )

    def response(req: httpx.Request) -> httpx.Response:
        requests.append(str(req.url))
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *")
        assert str(req.url) == url
        return httpx.Response(200, text=html, headers={"content-type": "text/html"})

    field = {"steps": [{"do": "read", "css": "resources", "attr": "data-info",
                        "json_select": {"groups": "items", "label_key": "title",
                                        "label": "^Spec Sheets$", "values": "list.url"}}]}
    playbook = {"variants": [{"name": "product", "match": {"css": "h1"},
                              "fields": {"spec_sheet": field}}]}
    async with httpx.AsyncClient(transport=httpx.MockTransport(response)) as client:
        browser = HtmlPlaybookBrowser(client, tmp_path, delay=0)
        page = await replay_page(browser, playbook, url)
        assert page["fields"]["spec_sheet"] == [sheet]
        await browser.goto(url)
    assert requests == [url]


@pytest.mark.asyncio
async def test_html_playbook_rejects_attachment_body_and_holds_challenge(tmp_path: Path) -> None:
    class Unreadable(httpx.AsyncByteStream):
        async def __aiter__(self):
            pytest.fail("read an attachment body")
            yield b""

    def response(req: httpx.Request) -> httpx.Response:
        match req.url.path:
            case "/robots.txt":
                return httpx.Response(200, text="User-agent: *")
            case "/p/attachment":
                return httpx.Response(200, headers={"content-type": "application/pdf"},
                                      stream=Unreadable())
            case "/p/blocked":
                return httpx.Response(429, headers={"Retry-After": "120"})
            case _:
                pytest.fail("sent a request during cooldown")

    async with httpx.AsyncClient(transport=httpx.MockTransport(response)) as client:
        browser = HtmlPlaybookBrowser(client, tmp_path, delay=0)
        await browser.goto("https://x.com/p/attachment")
        assert browser.status == 0
        with pytest.raises(SiteCooldown):
            await browser.goto("https://x.com/p/blocked")
        with pytest.raises(SiteCooldown):
            await browser.goto("https://x.com/p/another")


@pytest.mark.asyncio
async def test_cooldown_holds_live_requests_but_not_cached_pages(tmp_path: Path) -> None:
    def response(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/p/live":
            return httpx.Response(429, headers={"Retry-After": "120"})
        pytest.fail(f"live request during cooldown: {req.url}")

    async with httpx.AsyncClient(transport=httpx.MockTransport(response)) as client:
        browser = HtmlPlaybookBrowser(client, tmp_path, delay=0)
        url = "https://x.com/p/cached"
        browser.fetcher._store(url, ".html", url, 200, b"<h1>Cached</h1>", "text/html")
        with pytest.raises(SiteCooldown):
            await browser.goto("https://x.com/p/live")  # 429 sets the hold
        await browser.goto(url)  # cached: no request, so the hold does not apply
        assert browser.status == 200 and browser.soup.h1.text == "Cached"
        with pytest.raises(SiteCooldown):
            await browser.goto("https://x.com/p/other-live")

@pytest.mark.asyncio
async def test_html_only_read_alt_on_img_with_duplicate_class(tmp_path: Path) -> None:
    browser = HtmlPlaybookBrowser(httpx.AsyncClient(), tmp_path, delay=0)
    from catalog_skills.site_playbook_html import _soup

    browser.soup = _soup('<img class="additional-option" src="/b.svg" alt="Bluetooth" '
                         'class="float-left"><img class="additional-option" alt="DLC">')
    r = await browser.evaluate_step({"do": "read", "css": "img.additional-option",
                                     "attr": "alt", "all": True})
    assert r["values"] == ["Bluetooth", "DLC"]


@pytest.mark.asyncio
async def test_html_only_jsonld_matches_browser_semantics(tmp_path: Path) -> None:
    from catalog_skills.site_playbook_html import _soup

    browser = HtmlPlaybookBrowser(httpx.AsyncClient(), tmp_path, delay=0)
    browser.soup = _soup(
        '<script type="application/ld+json">{bad json</script>'
        '<script type="application/ld+json">'
        + json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": ["Product", "Thing"],
                        "productID": "SKU-1",
                        "brand": {"@type": "Brand", "name": "ACME"},
                        "image": ["https://x.com/a.jpg", "https://x.com/a.jpg", "  "],
                        "inStock": False,
                        "count": 0,
                        "custom": {"nested": {"@type": "ProductModel", "name": "Nested Model"}},
                    },
                    {
                        "@type": "BreadcrumbList",
                        "itemListElement": [
                            {"@type": "ListItem", "name": "Home"},
                            {"@type": "ListItem", "name": "Sensors"},
                        ],
                    },
                ],
            }
        )
        + "</script>"
    )

    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "Product", "key": "productID"}
    ) == {"ok": True, "values": ["SKU-1"], "why": ""}
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "Product", "key": "brand.name"}
    ) == {"ok": True, "values": ["ACME"], "why": ""}
    # Non-scalar dict leaf is skipped instead of emitting Python repr
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "Product", "key": "brand"}
    ) == {"ok": False, "values": [], "why": "no Product.brand"}
    # Duplicate values preserved without dedupe, whitespace dropped, all=False takes first
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "Product", "key": "image", "all": True}
    ) == {"ok": True, "values": ["https://x.com/a.jpg", "https://x.com/a.jpg"], "why": ""}
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "Product", "key": "image"}
    ) == {"ok": True, "values": ["https://x.com/a.jpg"], "why": ""}
    # Union type and arbitrary nested walk match STEP_JS
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "ProductModel|Offer", "key": "name"}
    ) == {"ok": True, "values": ["Nested Model"], "why": ""}
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "BreadcrumbList", "key": "itemListElement.name", "all": True}
    ) == {"ok": True, "values": ["Home", "Sensors"], "why": ""}
    # JS String(false) / String(0)
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "Product", "key": "inStock"}
    ) == {"ok": True, "values": ["false"], "why": ""}
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "Product", "key": "count"}
    ) == {"ok": True, "values": ["0"], "why": ""}
    # Case-sensitive type match
    assert await browser.evaluate_step(
        {"do": "jsonld", "type": "product", "key": "productID"}
    ) == {"ok": False, "values": [], "why": "no product.productID"}


@pytest.mark.asyncio
async def test_html_only_pairs_pick_label_and_extract(tmp_path: Path) -> None:
    from catalog_skills.site_playbook_html import _soup

    browser = HtmlPlaybookBrowser(httpx.AsyncClient(), tmp_path, delay=0)
    browser.soup = _soup(
        '<div id="specs">'
        '<h3><span class="k">Width</span><em class="v">10 mm</em></h3>'
        '<h3><span class="k">Width</span><em class="v">10 mm</em></h3>'
        '<h3><span class="k">Same</span></h3>'
        '<h3><span class="k">MissingVal</span></h3>'
        '<h3><span class="k" aria-label="Color"></span><em class="v">Red</em></h3>'
        '</div>'
        '<ul>'
        '<li class="product-spec"><strong class="key">Certifications</strong>'
        '<span class="val">UL, CSA</span></li>'
        '</ul>'
        '<div class="grp"><span>Voltage</span></div>'
        '<div class="item"><span class="k">Nominal</span><em class="v">24 V</em></div>'
    )

    step = {"do": "read", "css": "#specs h3", "pairs": ["span.k", "em.v"], "all": True}
    assert await browser.evaluate_step(step) == {
        "ok": True,
        "values": [["Width", "10 mm"], ["Color", "Red"]],
        "why": "",
    }
    assert await browser.evaluate_step({**step, "all": False}) == {
        "ok": True,
        "values": [["Width", "10 mm"]],
        "why": "",
    }
    # Same node skipped
    assert await browser.evaluate_step(
        {"do": "read", "css": "#specs h3", "pairs": ["span.k", "span.k"], "all": True}
    ) == {"ok": False, "values": [], "why": "no matching HTML value"}
    # pick=0, pick=1, negative/oob pick match JS indexing
    assert await browser.evaluate_step({**step, "pick": 0}) == {
        "ok": True,
        "values": ["Width", "Color"],
        "why": "",
    }
    assert await browser.evaluate_step({**step, "pick": 1, "all": False}) == {
        "ok": True,
        "values": ["10 mm"],
        "why": "",
    }
    assert await browser.evaluate_step({**step, "pick": -1}) == {
        "ok": False,
        "values": [],
        "why": "no matching HTML value",
    }
    assert await browser.evaluate_step({**step, "pick": 2}) == {
        "ok": False,
        "values": [],
        "why": "no matching HTML value",
    }
    # label matches element itself (li.product-spec) and previous sibling element
    assert await browser.evaluate_step(
        {
            "do": "read",
            "css": "li.product-spec",
            "label": "Certifications",
            "pairs": ["strong.key", "span.val"],
            "pick": 1,
        }
    ) == {"ok": True, "values": ["UL, CSA"], "why": ""}
    assert await browser.evaluate_step(
        {
            "do": "read",
            "css": ".item",
            "label": "Voltage",
            "pairs": ["span.k", "em.v"],
            "pick": 1,
            "extract": r"(\d+)\s*V",
        }
    ) == {"ok": True, "values": ["24"], "why": ""}
    # invalid pairs and within remain rejected
    assert (await browser.evaluate_step({"do": "read", "css": "h3", "pairs": ["span"]}))[
        "why"
    ] == "invalid pairs selector"
    assert (await browser.evaluate_step({"do": "read", "within": "Specs", "css": "h3"}))[
        "why"
    ] == "requires browser DOM"
