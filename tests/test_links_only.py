from catalog_skills.links_only import links_for

PAGE = """<html><h1>Box AB-1</h1>
<a href="https://x.com/catalogfull/brand.pdf">Full Catalog</a>
<a href="https://x.com/install/AB-1.pdf">Installation Instructions</a></html>"""


def test_ladder_without_opening_any_pdf() -> None:
    docs, fb, url = links_for(PAGE, "https://x.com/p/1")
    assert fb == "catalog_link" and url.endswith("brand.pdf")
    assert "installation" in docs
    _, fb2, url2 = links_for("<html><h1>Box</h1></html>", "https://x.com/p/2")
    assert (fb2, url2) == ("product_page_as_spec_sheet", "https://x.com/p/2")
    sheet = PAGE + '<a href="https://x.com/specsheet/AB-1.pdf">Spec Sheet</a>'
    assert links_for(sheet, "https://x.com/p/1")[1] == "linked_spec_sheet_unproven"
