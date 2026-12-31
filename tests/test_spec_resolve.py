"""Offline tests for the deterministic spec-sheet resolver.

Each case reproduces a false positive or a miss seen on the example/TPI spec-sheet pass.
"""

from __future__ import annotations

import json
from pathlib import Path

import httpx

from catalog_skills.spec_resolve import (
    Fetcher,
    apply_decisions,
    bridge_keys,
    bundle_api_candidates,
    discover_sources,
    garbled_ratio,
    is_index_page,
    key_pattern,
    learn_url_templates,
    match_page,
    page_links,
    placeholder_reason,
    tech_values,
    usable_key,
)

ROW_PAGE = """HR Series Hot Room Heaters
MFG CATALOG   MODEL        VOLTS/PH  KW    DIMENSIONS     HP   AMPS  CFM   LBS
03968102      HR-P3-20.0   480 / 3   20.0  18 X 26 X 36   3/4  26    2200  31.4
03968202      HR-P3-24.0   480 / 3   24.0  18 X 26 X 36   3/4  31    2200  43.9
"""

INDEX_PAGE = "Product Index Listing\n MODEL PAGE MODEL PAGE\n" + "\n".join(
    f" HR-P3-{i}.0 119 J34{i}A1 35 K33{i} 44" for i in range(10, 70)
)


def test_usable_key_rejects_description_words_and_short_codes() -> None:
    assert not usable_key("GUARD")
    assert not usable_key("FAN BLADE")
    assert not usable_key("A12")
    assert usable_key("RH35X")
    assert usable_key("64337-007")


def test_key_never_matches_inside_a_longer_code() -> None:
    pat = key_pattern("64337")
    assert not pat.search("01363402 64337-068 1")
    assert not key_pattern("TAT-30").search("03981902 TAT-30/1T ER 30")
    assert key_pattern("CES-12A HD").search("CES 12A-HD 12” X 12”")
    assert key_pattern("RHG-1012A").search("RHG-1012A 104 T5100")


def test_index_pages_are_skipped_and_header_rows_are_not() -> None:
    assert is_index_page(INDEX_PAGE)
    assert is_index_page("TABLE OF CONTENTS\nUnit heaters 12\n")
    # 'Color Rendering Index' on a lighting sheet is not an index page
    assert not is_index_page("LED Downlight\nColor Rendering Index 90\n" + ROW_PAGE)
    assert match_page(INDEX_PAGE, ["HR-P3-20.0"], "HR-P3-20.0", "u", 1) is None


def test_exact_row_needs_three_values_after_removing_other_codes() -> None:
    hit = match_page(ROW_PAGE, ["HR-P3-20.0"], "HR-P3-20.0", "https://x/cat.pdf", 120)
    assert hit is not None and hit.kind == "exact_row"
    assert hit.page == 120 and "03968102" not in hit.values
    # a kit row made of other part numbers and one weight is only a mention
    kit = "08745202 07990002 UHP 24-P 75 07962302 ACU 24-P 75"
    assert tech_values(kit, ["08745202"]) == ["75", "75"]
    weak = match_page("UHP-PJR kits\n" + kit, ["08745202"], "UHP 24-PJR", "u", 5)
    assert weak is not None and weak.kind == "mention"
    # three weights beside six component codes is still a kit, not a ratings row
    kit3 = kit + " 07964002 ACU 24-PO 79"
    assert match_page(kit3, ["08745202"], "UHP 24-PJR", "u", 5).kind == "mention"
    side_by_side = "36” 1/2 500 7.8 / 3.9 6,900 14000 / 360 08508902 PB 36-B-HL* 135 " \
                   "08509502 PBS 36-B-HL 160"
    assert match_page(side_by_side, ["PB 36-B-HL"], "PB 36-B-HL", "u", 12).kind == "exact_row"


def test_garbled_pages_are_flagged_not_trusted_silently() -> None:
    garbled = ROW_PAGE + " ".join(["e e re re or t th o h"] * 10)
    assert garbled_ratio(garbled) > 0.45
    hit = match_page(garbled, ["HR-P3-20.0"], "HR-P3-20.0", "u", 1)
    assert hit is not None and "pdf_text_layer_garbled_check_visually" in hit.flags


def test_identity_bridge_only_from_records_naming_the_exact_sku() -> None:
    payload = [
        {"Name": "hr-series", "Sections": [{"Tables": [{"Models": [
            {"PcnCatalogNumber": "03968102", "Number": "HR-P3-20.0", "ImagePath": "/i/a.jpg"},
            {"PcnCatalogNumber": "03968202", "Number": "HR-P3-24.0"},
        ]}]}]},
    ]
    assert bridge_keys(payload, "HR-P3-20.0") == ["03968102"]
    # a part whose 'model' is a description contributes nothing beyond itself
    parts = [{"PcnCatalogNumber": "56806001", "Number": "FAN BLADE"}]
    assert bridge_keys(parts, "56806001") == []
    assert bridge_keys(payload, "HR-P3-99.0") == []
    # a part record names the model it FITS in `table`: never an identity
    fits = [{"product": "fes-series", "table": "FES-0924-1C", "tab": "ReplacementParts",
             "pcn": "58027038", "number": "CONTACTOR 3P 50A 208/240V"},
            {"product": "3340", "table": "RELAYS", "pcn": "58027038", "number": "RELAY"}]
    assert bridge_keys(fits, "58027038") == []
    # one SKU mapped to two catalog numbers is ambiguous
    two = [{"pcn": "01357602", "number": "64337"}, {"pcn": "01357702", "number": "64337"}]
    assert bridge_keys(two, "64337") == []


def test_bridged_row_printing_a_longer_variant_of_the_sku_is_held() -> None:
    row = "04883202 4 240 9500 32414 39.6 22.89 31 01357602 64337-017"
    hit = match_page(row, ["64337", "01357602"], "64337", "u", 91)
    assert hit is not None and hit.kind == "mention"


def test_url_templates_need_support_and_embed_the_sku_in_the_path() -> None:
    rows = [{"manufacturer": "Hubbell", "sku": s,
             "spec_sheet_url": f"https://hubbellcdn.com/specsheet/{s}_Specsheet.pdf#page=1"}
            for s in ("HBL2310", "HBL5262", "CR20WHI")]
    rows.append({"manufacturer": "Other", "sku": "AB1234",
                 "spec_sheet_url": "https://other.com/AB1234.pdf"})
    got = learn_url_templates(rows)
    assert got == {"Hubbell": ["https://hubbellcdn.com/specsheet/{sku}_Specsheet.pdf"]}


def test_literature_links_and_pdf_skips() -> None:
    html = """<a href="/catalogs--flyers.html">Catalogs &amp; Flyers</a>
    <a href="https://partner.com/catalog">Partner catalog</a>
    <a href="/uploads/tpi_electric_heat_8-05.pdf">Electric heat catalog</a>
    <a href="/uploads/warranty.pdf">Warranty</a><a href="/about">About</a>"""
    lit, pdfs = page_links(html, "https://www.tpicorp.com/")
    assert lit == ["https://www.tpicorp.com/catalogs--flyers.html"]
    assert pdfs == ["https://www.tpicorp.com/uploads/tpi_electric_heat_8-05.pdf"]


async def test_catalog_named_only_in_title_attribute_ranks_first(tmp_path: Path) -> None:
    flyers = "".join(f'<a href="/u/flyer{i}.pdf">Download File</a>' for i in range(5))
    pages = {"/robots.txt": "", "/": '<a href="/catalogs">Catalogs</a>',
             "/catalogs": flyers + '<a title="Download file: Heating &amp; Controls Catalog" '
                                   'href="/u/tpi_electric_heat_8-05.pdf">Download File</a>'}

    def handler(request: httpx.Request) -> httpx.Response:
        body = pages.get(request.url.path)
        return httpx.Response(200, text=body, headers={"content-type": "text/html"}) \
            if body is not None else httpx.Response(404)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        found = await discover_sources(Fetcher(client, tmp_path, delay=0),
                                       ["https://www.tpicorp.com/"], max_pdfs=2)
    assert found["pdfs"][0] == "https://www.tpicorp.com/u/tpi_electric_heat_8-05.pdf"


def test_bundle_api_candidates_from_spa_bundle() -> None:
    js = ('const Zd={catalogBasePath:"/api/catalog",commonBasePath:"/api/common"};'
          "fetch(`${e}/GetSearchResultsGrouped?keyword=${encodeURIComponent(c)}&page=${d}`)")
    got = bundle_api_candidates(js)
    assert got["base_paths"] == ["/api/catalog", "/api/common"]
    assert any("GetSearchResultsGrouped?keyword=" in t for t in got["templates"])


def test_placeholder_rows_never_reach_the_network() -> None:
    assert placeholder_reason({"sku": "P001", "product_url": "example.com/product1"})
    assert placeholder_reason({"sku": "12345AB", "product_url": "https://www.southwire.com/x"})
    assert placeholder_reason({"sku": "Municipal Power", "product_url": ""})
    assert placeholder_reason({"sku": "HR-P3-20.0", "product_url": "https://tpicorp.com"}) is None


async def test_discovery_finds_literature_pdfs_without_robots(tmp_path: Path) -> None:
    pages = {
        "/robots.txt": "User-agent: *\nDisallow: /private/\n",
        "/": '<a href="/literature">Literature</a><script src="/assets/app.js"></script>',
        "/literature": '<a href="/docs/full-catalog.pdf">Catalog</a>'
                       '<a href="/private/secret.pdf">x</a>',
        "/assets/app.js": 'fetch("/api/catalog/GetSite")',
    }

    def handler(request: httpx.Request) -> httpx.Response:
        body = pages.get(request.url.path)
        ctype = "application/javascript" if request.url.path.endswith(".js") else "text/html"
        return httpx.Response(200, text=body, headers={"content-type": ctype}) if body \
            else httpx.Response(404)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        f = Fetcher(client, tmp_path, delay=0)
        found = await discover_sources(f, ["https://www.maker.com/"])
    assert found["literature_pages"] == ["https://www.maker.com/literature"]
    assert "https://www.maker.com/docs/full-catalog.pdf" in found["pdfs"]
    assert found["api_candidates"]["fetch_targets"] == ["/api/catalog/GetSite"]


async def test_refusals_are_not_cached(tmp_path: Path) -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        calls["n"] += 1
        return httpx.Response(403 if calls["n"] == 1 else 200, text="ok")

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        f = Fetcher(client, tmp_path, delay=0)
        assert (await f.get("https://a.com/x"))[0] == 403
        assert (await f.get("https://a.com/x"))[0] == 200
        assert f.blocked["403"] == 1
        assert (await f.get("https://a.com/big", max_bytes=1))[0] == 0
        assert f.blocked["too_large"] == 1


def test_apply_decisions_moves_only_accepted_packets(tmp_path: Path) -> None:
    (tmp_path / "verified.csv").write_text("product_id\n")
    (tmp_path / "unresolved.csv").write_text(
        "product_id,manufacturer_id,manufacturer,sku,reason,next_source\n"
        "1,9,TPI,AB1234,held,x\n2,9,TPI,CD5678,held,x\n")
    packet = {"type": "row_review", "product_id": "1", "sku": "AB1234",
              "candidate": {"url": "https://t/c.pdf", "page": 7, "line": "AB1234 1/2 HP",
                            "key": "AB1234", "flags": []}}
    (tmp_path / "decision_packets.jsonl").write_text(json.dumps(packet) + "\n")
    answers = tmp_path / "answers.jsonl"
    answers.write_text(json.dumps({"product_id": "1", "verdict": "accept", "reason": "row"})
                       + "\n" + json.dumps({"product_id": "2", "verdict": "accept"}) + "\n")
    assert apply_decisions(tmp_path, answers) == {"accepted": 1, "skipped": 1}
    verified = (tmp_path / "verified.csv").read_text()
    assert "https://t/c.pdf#page=7" in verified and "+review" in verified
    assert "AB1234" not in (tmp_path / "unresolved.csv").read_text()


def test_side_by_side_neighbour_values_and_index_leaders_do_not_count() -> None:
    side = ("42008 10\u201d ADJUSTABLE WRENCH 40117 7\u201d 45 DEGREE BEND POINT "
            "46925 7 MM X 3\u201d\n")
    assert match_page(side, ["40117"], "40117", "u", 1).kind == "mention"
    leader = "A8110 ............ 74 K5039 .............. 56 40\n"
    assert match_page(leader, ["K5039"], "K5039", "u", 1).kind == "mention"
    row = "S9995-B-XL C.P. 1 11 15 26\n"
    assert match_page(row, ["S9995-B-XL"], "S9995-B-XL", "u", 1).kind == "exact_row"


def test_a_footnote_ending_in_the_code_is_not_a_row() -> None:
    note = ("SWITCH AVAILABLE ON ALL UNITS EXCEPT 480V, 3-PHASE, 4 OPTIONAL OPTIONAL "
            "OPTIONAL 44066001\n")
    assert match_page(note, ["44066001"], "44066001", "u", 5).kind == "mention"


def test_record_fields_reads_parents_and_rejects_differing_duplicates() -> None:
    from catalog_skills.spec_resolve import record_fields
    model = {"PcnCatalogNumber": "04883902", "Number": "FSP-3124-1", "ImagePath": None}
    prod = {"DisplayName": "FSP Series", "ImagePath": "/i/FSP.png",
            "Series": {"DisplayName": "PORTABLE", "Category": {"DisplayName": "Heating"}},
            "Tables": [{"DisplayName": "Standard Models", "Models": [model]}]}
    got = record_fields([prod, prod], "FSP-3124-1", "https://t.com/api/x")
    assert got["PcnCatalogNumber"] == "04883902"
    assert "image_url" not in got and got["family_image_url"] == "https://t.com/i/FSP.png"
    assert got["category_path"].startswith("Heating > PORTABLE > FSP Series")
    other = {**prod, "Tables": [{"Models": [{**model, "PcnCatalogNumber": "1"}]}]}
    assert record_fields([prod, other], "FSP-3124-1", "https://t.com/api/x") == {}


def test_product_page_pdfs_keeps_the_products_own_sheet_from_embedded_state() -> None:
    from catalog_skills.spec_resolve import product_page_pdfs
    html = ('<a href="https://hubbellcdn.com/catalogfull/RACO_FullCatalog.pdf">Catalog</a>'
            '<script>{"u":"https:\\u002F\\u002Fhubbellcdn.com\\u002Fspecsheet\\u002F'
            'BRDY_CA-B4F24N-SPEC-FR.pdf","e":"https:\\u002F\\u002Fhubbellcdn.com\\u002F'
            'specsheet\\u002FBRDY_CA-B4F24N-SPEC-EN.pdf"}</script>')
    got = product_page_pdfs(html, "https://www.hubbell.com/x/p/1", ["B4F24N"])
    assert got == ["https://hubbellcdn.com/specsheet/BRDY_CA-B4F24N-SPEC-EN.pdf",
                   "https://hubbellcdn.com/specsheet/BRDY_CA-B4F24N-SPEC-FR.pdf"]


def test_page_id_sku_takes_the_catalog_number_from_the_sheet_name() -> None:
    from catalog_skills.spec_resolve import page_id_sheets
    html = ('"https:\\u002F\\u002Fhubbellcdn.com\\u002Fspecsheet\\u002FWDK_MX-VHC1041-SPEC-EN.pdf"'
            '"https:\\u002F\\u002Fhubbellcdn.com\\u002Fspecsheet\\u002FWDK_MX-VHC1041-SPEC-ES.pdf"')
    url = "https://www.hubbell.com/hubbellmexico/en/products/x/p/10389257"
    assert page_id_sheets(html, url, "10389257") == [
        ("https://hubbellcdn.com/specsheet/WDK_MX-VHC1041-SPEC-EN.pdf", "VHC1041")]
    assert page_id_sheets(html, url, "VHC1041") == []  # a real SKU uses the normal path


async def test_pdf_is_deleted_after_extraction_and_text_reused(tmp_path: Path, monkeypatch) -> None:
    from catalog_skills import spec_resolve
    monkeypatch.setattr(spec_resolve, "pdf_pages", lambda path, *a: ["ABC-1234 240V 10A 5W"])
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(200, content=b"%PDF-1.7 fake",
                              headers={"content-type": "application/pdf"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        f = spec_resolve.Fetcher(client, tmp_path, delay=0)
        doc = await spec_resolve.load_document(f, "https://m.com/a.pdf", "t")
        again = await spec_resolve.load_document(f, "https://m.com/a.pdf", "t")
    assert doc.pages[0].page == 1 and again.sha256 == doc.sha256
    assert not list(tmp_path.glob("*.pdf")) and list(tmp_path.glob("*.pages.json"))
    assert calls.count("/a.pdf") == 1


def test_own_page_documents_with_opaque_names_are_candidates_but_declarations_are_not() -> None:
    from catalog_skills.spec_resolve import _retry_after, product_page_pdfs
    html = ('<a href="https://nvent.widen.net/c/1/original/n1487350-usen.pdf">Data Sheet</a>'
            '<a href="https://nvent.widen.net/c/2/original/nvent-rohs-declaration-efs-1.pdf">x</a>'
            '<a href="https://nvent.widen.net/c/3/original/ul-kder.e34440.pdf">x</a>')
    assert product_page_pdfs(html, "https://www.nvent.com/p", ["PH42841"]) == [
        "https://nvent.widen.net/c/1/original/n1487350-usen.pdf"]
    assert _retry_after("12") == 12 and _retry_after(None) == 1
    assert _retry_after("Wed, 21 Oct 2015 07:28:00 GMT") == 0
    assert _retry_after("600") == 600


def test_refused_page_retried_in_browser_and_bot_screen_stays_refused(tmp_path) -> None:
    import asyncio

    import httpx

    from catalog_skills.spec_resolve import Fetcher

    def handler(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow:\n")
        return httpx.Response(403, text="<title>Access Denied</title>")

    class FakeBrowser:
        async def fetch_html(self, url, wait_seconds=0):
            if "screen" in url:
                return url, "<title>Just a moment...</title>"
            return url, "<html><a href='/x.pdf'>Data sheet</a></html>"

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            f = Fetcher(c, tmp_path, delay=0)
            assert (await f.get("https://a.test/p.pdf", suffix=".pdf"))[0] == 403  # PDFs: no retry
            f.browser = FakeBrowser()
            ok = await f.get("https://a.test/p", suffix=".html")
            bad = await f.get("https://a.test/screen", suffix=".html")
            again = await f.get("https://a.test/p", suffix=".html")  # served from cache
            return ok, bad, again, f.blocked

    ok, bad, again, blocked = asyncio.run(run())
    assert ok[0] == 200 and b"Data sheet" in ok[1] and again == ok
    assert bad[0] == 403 and blocked["browser_refused"] == 1


def test_ocr_page_is_matched_but_flagged_for_a_visual_check() -> None:
    from catalog_skills.spec_resolve import OCR_MARK, match_page
    line = "QO120 120/240 VAC 10 kA 1 pole 20 A"
    plain = match_page(line, ["QO120"], "QO120", "u", 1)
    ocr = match_page(OCR_MARK + line, ["QO120"], "QO120", "u", 1)
    assert plain and ocr and ocr.kind == plain.kind
    assert "ocr_text_check_visually" in ocr.flags and "ocr_text_check_visually" not in plain.flags


def test_mistral_ocr_fills_blank_pages_when_key_is_set(tmp_path, monkeypatch) -> None:
    import catalog_skills.spec_resolve as sr
    monkeypatch.setenv("MISTRAL_API_KEY", "k")
    monkeypatch.setattr(sr.shutil, "which", lambda name: name)
    monkeypatch.setattr(sr.subprocess, "run", lambda *a, **k: type(
        "R", (), {"stdout": "real text layer here, long enough\f \f"})())
    monkeypatch.setattr(sr, "_mistral_ocr", lambda path, idx: {1: "| 0-338095-4 | 7.2 |"})
    pdf = tmp_path / "d.pdf"
    pdf.write_bytes(b"%PDF")
    pages = sr.pdf_pages(pdf)
    assert pages[0].startswith("real") and pages[1] == sr.OCR_MARK + "| 0-338095-4 | 7.2 |"


def test_vision_transcript_replaces_tesseract_page_and_drops_the_image(tmp_path) -> None:
    from catalog_skills.spec_resolve import (
        OCR_MARK,
        VISION_MARK,
        apply_vision,
        index_page,
        match_indexed,
    )
    (tmp_path / "abc-p2.png").write_bytes(b"png")
    (tmp_path / "abc-p2.txt").write_text(
        "1.90-3.30mm | 14-18 AWG | 3.27 | 3.95 | 3.38 | 4.56 | 2-2600020-2\n")
    pages = apply_vision(["text layer", OCR_MARK + "2-26OOO2O-2 garbled"], tmp_path, "abc")
    assert pages[0] == "text layer" and pages[1].startswith(VISION_MARK)
    assert not (tmp_path / "abc-p2.png").exists()
    hit = match_indexed(index_page(pages[1], "u", 2), ["2-2600020-2"], "2-2600020-2")
    assert hit and hit.kind == "exact_row" and "ocr_text_check_visually" in hit.flags


def test_title_block_match_needs_the_document_named_for_the_part_and_printed() -> None:
    from catalog_skills.spec_resolve import index_page, title_block_match
    url = "https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=DT04-12PA-BL06&DocType=Customer+Drawing"
    printed = [index_page("TITLE BLOCK: DT04-12PA-BL06 | RECEPTACLE", url, 1)]
    assert title_block_match(url, "DT04-12PA-BL06", printed)
    assert not title_block_match(url, "DT04-12PA-BL07", printed)  # other part, same family
    assert not title_block_match(url, "DT04-12PA-BL06", [index_page("blank", url, 1)])


def test_ocr_line_listing_several_parts_is_not_an_exact_row() -> None:
    from catalog_skills.spec_resolve import VISION_MARK, index_page, match_indexed
    code = "1-2473514-8"
    listed = VISION_MARK + f"P/N {code} (8POS) | P/N 1-2473514-6 | 12 V | 3.5 A | 0.64 mm | 85 C"
    row = VISION_MARK + f"{code} | 8 | 12 V | 3.5 A | 0.64 mm | 85 C"
    assert match_indexed(index_page(listed, "u", 1), [code], code).kind == "mention"
    assert match_indexed(index_page(row, "u", 1), [code], code).kind == "exact_row"


def test_vision_transcript_named_with_image_suffix_is_used(tmp_path) -> None:
    from catalog_skills.spec_resolve import VISION_MARK, apply_vision
    (tmp_path / "abc-p1.png.txt").write_text("TITLE BLOCK: 123 | X")
    assert apply_vision(["", ""], tmp_path, "abc")[0] == VISION_MARK + "TITLE BLOCK: 123 | X"


def test_ocr_sibling_lists_and_bare_integer_rows_do_not_verify() -> None:
    from catalog_skills.spec_resolve import VISION_MARK, index_page, match_indexed

    def kind(text, code):
        hit = match_indexed(index_page(VISION_MARK + text, "u", 1), [code], code)
        return hit.kind if hit else None
    assert kind("NO | P/N | COLOR | 85196-1 | 85196-2 | 85196-3", "85196-2") == "mention"
    assert kind("1-1564534-1 | H | 4 | A | 1 | 1", "1-1564534-1") == "mention"
    assert kind("6 | X | 5 | 17.5 | 27.4 | 32.4 | 1-2464043-6", "1-2464043-6") == "exact_row"


def test_dead_url_template_is_skipped_after_enough_misses() -> None:
    from catalog_skills.spec_resolve import _template_dead
    assert not _template_dead(39, 0)  # too early to judge
    assert _template_dead(40, 1)  # 2.5% -> dead
    assert not _template_dead(40, 2)  # 5% -> still useful


def test_page_labelled_spec_sheet_with_opaque_name_is_kept_next_to_code_named_pdf() -> None:
    from catalog_skills.spec_resolve import product_page_pdfs
    html = ('{"x":"https:\\u002F\\u002Fhubbellcdn.com\\u002Fsalesdrawings\\u002FCRT-15S.pdf"},'
            '"SPECIFICATIONS","https:\\u002F\\u002Fhubbellcdn.com\\u002Fspecsheet\\u002F'
            'BUSH-MER-SF-EN-03933.pdf","Menu","https://x.com/catalog/full-catalog.pdf"')
    got = product_page_pdfs(html, "https://www.hubbell.com/p/1", ["CRT-15S"])
    assert got[0] == "https://hubbellcdn.com/specsheet/BUSH-MER-SF-EN-03933.pdf"
    assert "https://hubbellcdn.com/salesdrawings/CRT-15S.pdf" in got
    assert not any("full-catalog" in u for u in got)


def test_oversize_download_stops_at_cap_and_is_never_refetched(tmp_path) -> None:
    import asyncio

    import httpx

    from catalog_skills.spec_resolve import Fetcher

    calls = []

    def handler(req: httpx.Request) -> httpx.Response:
        calls.append(str(req.url))
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        return httpx.Response(200, content=b"%PDF-" + b"x" * 5000)

    async def run() -> tuple:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            f = Fetcher(c, tmp_path, delay=0)
            first = await f.get("https://x.com/big.pdf", suffix=".pdf", max_bytes=1000)
            again = await f.get("https://x.com/big.pdf", suffix=".pdf", max_bytes=1000)
            return first, again, f

    first, again, f = asyncio.run(run())
    assert first[0] == 0 and again[0] == 0
    assert calls.count("https://x.com/big.pdf") == 1
    assert f.blocked["too_large"] == 1 and f.blocked["too_large_remembered"] == 1


async def test_fetcher_timeout_grows_only_after_timeout(tmp_path: Path) -> None:
    seen = []

    def respond(req: httpx.Request):
        seen.append(req.extensions["timeout"]["read"])
        if len(seen) == 1:
            raise httpx.ReadTimeout("retry")
        return httpx.Response(200, text="ready")

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        assert (await Fetcher(client, tmp_path).get("https://example.org/p"))[0] == 200
    assert seen == [5, 20]
