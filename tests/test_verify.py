import json

from catalog_skills.verify import check_row, page_facts

ROW = {"product_id": "1", "manufacturer": "M", "sku": "QO120", "product_name": "QO Breaker 20A",
       "category": "", "product_url": "https://m.test/p/qo120"}


def page(body: str, ld: dict | None = None) -> str:
    s = f'<script type="application/ld+json">{json.dumps(ld)}</script>' if ld else ""
    return f"<html><head><title>T</title>{s}</head><body>{body}</body></html>"


def verdicts(row, html):
    return {f["field"]: (f["verdict"], f["proposed"], f["rule"])
            for f in check_row(row, page_facts(html, row["product_url"]), html)}


def test_sku_printed_on_page_is_confirmed_and_breadcrumb_fills_blank_category() -> None:
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"position": 1, "name": "Home"}, {"position": 2, "name": "Breakers"},
        {"position": 3, "name": "Miniature"}]}
    v = verdicts(ROW, page("<h1>QO Breaker 20A</h1><p>Cat. no. QO120</p>", crumbs))
    assert v["sku"][0] == "confirmed" and v["product_name"][0] == "confirmed"
    assert v["category"] == ("corrected", "Breakers > Miniature", "breadcrumb_fills_blank")


def test_page_id_sku_corrected_from_structured_identifier() -> None:
    row = dict(ROW, sku="10389257", product_url="https://m.test/p/10389257")
    v = verdicts(row, page("<h1>QO Breaker 20A</h1>", {"@type": "Product", "sku": "VHC1041"}))
    assert v["sku"] == ("corrected", "VHC1041", "page_states_one_identifier")


def test_photo_name_sku_is_markup_only_conflict_and_lifecycle_flagged() -> None:
    row = dict(ROW, sku="PH39331")
    html = page('<img src="/dam/ph39331.png" alt="PH39331.jpg"><h1>QO Breaker 20A</h1>'
                "<p>This product is discontinued and replaced by QO120H.</p>")
    v = verdicts(row, html)
    assert v["sku"][2] == "sku_only_in_markup"
    assert v["lifecycle"][0] == "conflict" and "replaced by" in v["lifecycle"][1]


def test_placeholder_row_and_unfetched_page() -> None:
    fake = dict(ROW, sku="P001", product_name="Product 1")
    assert check_row(fake, None)[0]["rule"] == "placeholder_row"
    assert check_row(ROW, None)[0]["rule"] == "page_not_fetched"


def test_boilerplate_name_menu_lifecycle_and_header_part_are_ignored() -> None:
    row = dict(ROW, sku="QO120", product_name="QO Breaker 20A")
    html = page("<nav>Discontinued Products</nav><h1>QO Breaker 20A</h1><p>QO120</p>"
                "<p>Discontinued 210105, other connector</p>",
                {"@type": "Product", "name": "Powered By INxSQL"})
    v = verdicts(row, html)
    assert v["product_name"][0] == "confirmed" and "lifecycle" not in v


def test_stored_name_that_is_the_code_is_corrected() -> None:
    row = dict(ROW, sku="1SAP112100R0170", product_name="1Sap112100R0170")
    v = verdicts(row, page("<h1>TB521-ETH terminal base</h1><p>1SAP112100R0170</p>"))
    assert v["product_name"] == ("corrected", "TB521-ETH terminal base", "stored_name_is_the_code")


def test_notice_naming_another_part_is_not_this_products_lifecycle() -> None:
    html = page("<h1>Shear Bolt WEJTAP Connector</h1><p>QO120</p>"
                "<p>Discontinued 350121, Shear Bolt WEJTAP Series Connector</p>")
    v = verdicts(dict(ROW, product_name="Shear Bolt WEJTAP Connector"), html)
    assert "lifecycle" not in v
    gone = page("<h1>QO Breaker 20A</h1><p>QO120 is discontinued and replaced by QO120H.</p>")
    assert verdicts(ROW, gone)["lifecycle"][0] == "conflict"


def test_documents_typed_and_page_used_as_sheet_only_when_it_states_specs() -> None:
    from catalog_skills.verify import page_documents
    links = ('<a href="/d/QO120-install.pdf">Installation Instructions</a>'
             '<a href="/d/x.pdf" title="Data Sheet">Download</a>'
             '<a href="/d/sds.pdf">SDS</a><a href="/about">About</a>')
    kinds = {d["doc_type"] for d in page_documents(links, "https://m.test/p")}
    assert kinds == {"installation", "spec_sheet", "sds"}
    row = dict(ROW, current_spec_sheet_url="")
    specs = "".join(f"<tr><th>Spec {i}</th><td>{i} A</td></tr>" for i in range(6))
    v = verdicts(row, page(f"<h1>QO Breaker 20A</h1><p>QO120</p><table>{specs}</table>"))
    assert v["spec_sheet_url"] == ("corrected", ROW["product_url"], "product_page_as_spec_sheet")
    bare = verdicts(row, page("<h1>QO Breaker 20A</h1><p>QO120</p>"))
    assert bare["spec_sheet_url"][0] == "unverifiable"
    named = verdicts(row, page('<p>QO120</p><a href="/d/QO120-spec.pdf">Spec sheet</a>'))
    assert named["spec_sheet_url"][2] == "page_links_sheet_named_for_sku"


def test_sheet_file_name_must_name_this_sku_not_a_longer_one() -> None:
    from catalog_skills.verify import _names_sku
    assert _names_sku({"url": "https://m.test/QO120-spec.pdf", "label": ""}, "QO120")
    assert _names_sku({"url": "https://m.test/QO120_DS.pdf", "label": ""}, "QO120")
    assert not _names_sku({"url": "https://m.test/QO120H-spec.pdf", "label": ""}, "QO120")


def test_site_stated_document_type_wins_over_label() -> None:
    from catalog_skills.verify import page_documents
    html = ('<a href="https://x.widen.net/c/a/cfc.pdf?asset_type=Catalog">Fixing and Mounting</a>'
            '<a href="https://x.widen.net/c/b/i.pdf?asset_type=Installation%20Manual">SL</a>')
    assert [d["doc_type"] for d in page_documents(html, "https://x.test/p")] == [
        "catalog", "installation"]
