from catalog_skills.site_survey import (
    add_rendered_routes,
    apply_recipe,
    build_recipe,
    observe,
    pair_grid,
    state_documents,
    stratified,
)

PRODUCT = """<html><head><script type="application/ld+json">{"@type":"Product","sku":"AB-100",
"name":"Clamp AB-100","image":"https://x.com/i.jpg"}</script></head><body><h1>Clamp AB-100</h1>
<nav class="breadcrumb"><ol><li>Home</li><li>Clamps</li></ol></nav>
<div class="row g"><p>Voltage</p></div><div><p>600 V</p></div>
""" + "".join(f'<div class="spec-row"><span>Label{i}</span><span>{i}.5 mm</span></div>'
              for i in range(6)) + """
<a href="https://x.com/docs/specsheet/AB-100.pdf">Spec Sheet</a>
<a href="https://x.com/legal/warranty.pdf">Warranty</a>
<script>{"assetType":"INSTALLATION_MANUALS","url":"https:\\u002F\\u002Fcdn.x.com\\u002Fi\\u002FQ9.pdf"}</script>
</body></html>"""


def test_observe_reads_every_route_a_page_states() -> None:
    o = observe(PRODUCT, "https://x.com/p/1")
    assert {"type": "json_ld", "how": "Product.sku", "value": "AB-100"} in o["sku"]
    assert any(r["how"].startswith("a[href]") for r in o["spec_sheet"])
    inst = o["installation"][0]
    assert inst["type"] == "page_state" and inst["label"] == "INSTALLATION_MANUALS"
    assert any("div.spec-row" in r["how"] for r in o["specs"])


def test_pair_grid_finds_label_value_rows_and_a_selector() -> None:
    sel, rows = pair_grid(PRODUCT)
    assert sel == "div.spec-row" and rows >= 5


def test_recipe_counts_products_only_and_drops_site_furniture() -> None:
    pages = {f"https://x.com/p/{i}": PRODUCT.replace("AB-100", f"AB-10{i}") for i in range(6)}
    pages["https://x.com/about-us"] = "<html><h1>About</h1></html>"
    r = build_recipe("https://x.com", pages, {})
    assert r["sample_size"] == 6 and r["page_kinds"] == {"product": 6, "other": 1}
    assert "https://x.com/about-us" in r["not_product_pages"]
    assert r["fields"]["sku"]["status"] == "proven"
    assert r["fields"]["spec_sheet"]["routes"][0]["how"] == 'a[href*="/specsheet/"]'
    assert all("warranty" not in str(x) for x in r["fields"]["certificate"]["routes"])
    assert apply_recipe(r, pages["https://x.com/p/1"], "https://x.com/p/1")["sku"]


def test_state_documents_and_stratified_sample() -> None:
    docs = state_documents(PRODUCT, "https://x.com/p/1")
    assert {"url": "https://cdn.x.com/i/Q9.pdf", "label": "INSTALLATION_MANUALS",
            "doc_type": "installation"} in docs
    urls = [f"https://x.com/{c}/p{i}" for c in "abc" for i in range(5)]
    assert {u.split("/")[3] for u in stratified(urls, 3)} == {"a", "b", "c"}


def test_no_product_pages_is_not_proven() -> None:
    r = build_recipe("https://x.com", {"https://x.com/about": "<html><h1>About</h1></html>"}, {})
    assert r["sample_size"] == 0
    assert r["fields"]["sku"]["status"] == "no_product_pages_in_sample"


def test_woocommerce_product_without_structured_sku_is_counted() -> None:
    product = "https://x.com/product/wall-plate/"
    other_product = "https://x.com/product/switch/"
    listing = "https://x.com/shop/"
    recipe = build_recipe("https://x.com", {
        product: '<body class="single-product woocommerce"><h1>Wall plate</h1></body>',
        other_product: '<body class="single-product woocommerce"><h1>Switch</h1></body>',
        listing: '<body class="woocommerce"><h1>Shop</h1></body>',
    }, {})
    assert recipe["sample_size"] == 2
    assert recipe["product_url_marker"] == "/product/"
    assert recipe["not_product_pages"] == {listing: "other"}


def test_rendered_routes_count_pages_skip_consent_ui_and_report_gain() -> None:
    static = {f"https://x.com/p/{i}": "<html><h1>P</h1></html>" for i in range(2)}
    r = build_recipe("https://x.com", static, {})
    links = "".join(f'<a href="https://x.com/specsheet/AB-{j}.pdf">Spec</a>' for j in range(3))
    consent = "".join(f'<div class="ot-grp-hdr1"><span>L{k}</span><span>{k}.5 mm</span></div>'
                      for k in range(6))
    rendered = {u: ("<html><h1>P</h1>" + links + consent + "</html>", []) for u in static}
    add_rendered_routes(r, rendered, static)
    sheet = [x for x in r["fields"]["spec_sheet"]["routes"] if x["type"] == "browser_css"]
    assert sheet[0]["proof"] == "2/2 rendered" and sheet[0]["how"] == 'a[href*="/specsheet/"]'
    assert r["fields"]["spec_sheet"]["rendered_adds_over_static"] == "2/2"
    assert not [x for x in r["fields"]["specs"]["routes"] if "ot-" in x["how"]]



def test_etim_recorded_only_when_the_page_states_it() -> None:
    from catalog_skills.site_survey import observe

    assert observe("<p>ETIM class EC002710 (LED driver)</p>", "https://x.com/p/1")["etim"]
    assert not observe("<p>LED driver 24V</p>", "https://x.com/p/1").get("etim")


def _furniture_page(i: int) -> str:
    menu = "".join(f'<div class="col-item"><span>Menu{k}</span><span>Link{k}</span></div>'
                   for k in range(8))
    specs = "".join(f'<tr><td><span>Spec{k}</span></td><td>{i}{k} W</td></tr>'
                    for k in range(6))
    return f"""<html><head><meta property="og:image" content="/media/logo_png-brand.png">
<script type="application/ld+json">{{"@type":"BreadcrumbList","itemListElement":[
{{"position":1,"name":"Brand Lighting"}},{{"position":2,"name":"P{i}"}}]}}</script></head>
<body><nav class="mega-menu">{menu}</nav><h1>P{i}</h1>
<table class="specifications-table">{specs}<tr><td>Series</td><td>SER-{i}</td></tr></table>
<a href="/docs/p{i}-spec.pdf">Spec Sheet</a></body></html>"""


def test_constant_values_are_site_furniture_and_menus_are_not_specs() -> None:
    pages = {f"https://x.com/p/{i}": _furniture_page(i) for i in range(6)}
    r = build_recipe("https://x.com", pages, {})
    f = r["fields"]
    assert f["image"]["status"] == "not_found_on_sample"  # og:image = logo on every page
    assert f["image"]["routes"][0]["status"] == "site_furniture"
    assert f["category"]["status"] == "not_found_on_sample"  # "Brand > <name>" only
    assert f["specs"]["routes"][0]["how"] == "table.specifications-table tr (label, value)"
    assert not [x for x in f["specs"]["routes"] if "col-item" in x["how"]]
    assert {x["field"] for x in r["site_furniture_routes"]} == {"image", "category"}
    assert f["sku"]["status"] == "proven" and f["sku"]["routes"][0]["examples"][0]["value"] \
        .startswith("SER-")


def test_stratified_skips_id_segments_and_is_not_file_order() -> None:
    urls = [f"https://x.com/products/detail/{1000 + i}/{b}/p{i}"
            for i, b in enumerate(["brand-a"] * 20 + ["brand-b"] * 5 + ["brand-c"] * 5)]
    picked = stratified(urls, 3)
    assert {u.split("/")[6] for u in picked} == {"brand-a", "brand-b", "brand-c"}
    flat = [f"https://x.com/product/p{i:03d}" for i in range(100)]
    assert stratified(flat, 10) != flat[:10]
    assert stratified(flat, 10) == stratified(flat, 10)  # seeded: same sample each run


def test_printed_codes_woocommerce_drupal_and_series_row() -> None:
    woo = '<div class="product_meta"><span class="sku_wrapper"><span class="sku">AHB</span>'
    drupal = '<h1>Aerion</h1><p class="catalog">\n  FARL-22\n</p>'
    row = "<table><tr><td>Catalog #</td><td>RSAO</td></tr></table>"
    assert observe(woo, "https://x.com/p")["sku"][0]["value"] == "AHB"
    assert observe(drupal, "https://x.com/p")["sku"][0]["value"] == "FARL-22"
    assert observe(row, "https://x.com/p")["sku"][0] == {
        "type": "css", "how": 'tr row "Catalog #" -> value cell', "value": "RSAO"}


def test_query_routed_product_requires_printed_item_number() -> None:
    from catalog_skills.site_survey import classify_pages

    url = "https://x.com/index.php?route=product/product&product_id=22224"
    listing = "https://x.com/index.php?route=product/category&path=1"
    no_item_number = "https://x.com/index.php?route=product/product&product_id=22225"
    detail = ('<div class="row list-group-item"><div class="detail_head">Item number:</div>'
              '<div class="detail_content">41260-12</div></div>')
    pages = {url: detail, listing: detail, no_item_number: detail.replace("Item number", "UPC")}
    observations = {u: observe(page, u) for u, page in pages.items()}

    kinds, _ = classify_pages(pages, observations)

    assert kinds == {url: "product", listing: "other", no_item_number: "other"}
    assert observations[url]["sku"][0]["value"] == "41260-12"


def test_generic_download_links_are_typed_by_their_section() -> None:
    accordion = """<div class="accordion-item"><h2 class="accordion-header"><button>Tech Sheets
</button></h2><div class="accordion-collapse"><ul><li><div class="downloadable-file">
<span class="filename">HP-2 Pendant</span><div class="file-links">
<a href="/files/FL_HP2_TS.pdf">Download</a></div></div></li></ul></div></div>
<h5>Guides</h5><ul><li><a href="/files/FL_HP2_IN.pdf">Download</a></li></ul>"""
    o = observe(accordion, "https://x.com/p")
    assert o["spec_sheet"][0]["how"] == 'a[href] under heading "tech sheet"'
    assert not o.get("installation")  # "Guides" names no type and the link says nothing


def test_check_runs_hand_routes_as_written_and_reads_cache_only(tmp_path) -> None:
    import asyncio

    import httpx

    from catalog_skills.site_survey import _fetch_pages
    from catalog_skills.spec_resolve import Fetcher

    page = '<div class="product_meta"><span class="sku">AHB</span></div><h1>AHB</h1>'
    recipe = {"fields": {
        "sku": {"routes": [{"type": "css", "how": ".product_meta span.sku"}]},
        "name": {"routes": [{"type": "css", "how": "h1"}]},
        "specs": {"routes": [{"type": "css", "how": "div.mega (label, value)"}]},
        "image": {"routes": [{"type": "css", "how": "h1", "status": "site_furniture"}]}}}
    assert apply_recipe(recipe, page, "https://x.com/p") == {
        "sku": "css: .product_meta span.sku", "name": "css: h1"}
    Fetcher(httpx.AsyncClient(), tmp_path)._store("https://x.com/p", ".html", "https://x.com/p",
                                                    200, page.encode(), "text/html")
    pages, failures = asyncio.run(_fetch_pages(["https://x.com/p", "https://x.com/q"],
                                               tmp_path, 0, cache_only=True))
    assert list(pages) == ["https://x.com/p"] and failures == {"https://x.com/q": "not in cache"}


def test_store_controls_are_not_specs():
    from catalog_skills.catalog_ops import extract_compact_page_evidence

    url = "https://example.org/product"
    html = """<table class="variations"><tr><th>Size</th><td>
      <select><option>Choose an option</option><option>4ft</option></select><a>Clear</a>
      </td></tr><tr><td>Size</td><td>4ft</td></tr>
      <tr><td>Finish</td><td>Clear</td></tr>
      <tr><td>Price</td><td>$10</td></tr>
      <tr><td>Availability</td><td>In stock</td></tr>
      <tr><td>List price</td><td>$14</td></tr></table>"""
    evidence = extract_compact_page_evidence(url, html)
    assert evidence["specifications"] == {"Size": "4ft", "Finish": "Clear"}
    assert not observe(html, url).get("specs")
