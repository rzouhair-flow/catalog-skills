import json

from _tools.discovery.evidence import enrich, pdf_fields

from catalog_skills.catalog_ops import extract_compact_page_evidence


def test_page():
    url = "https://example.org/product/foo123"
    html = """
    <header><a href="wrong.pdf">Spec sheet</a></header>
    <script type="application/ld+json">{}</script>
    <div class="woocommerce-product-gallery"><img data-src="/a.jpg"></div>
    <table class="variations"><tr><td>Size</td><td><select>
    <option value="">Choose an option</option><option value="4">4 ft</option>
    </select>Clear</td></tr></table>
    <table><tr><td>Material</td><td>Steel</td></tr></table>
    <a href="install.pdf">Installation Guide</a>
    <a href="sheet.pdf">Spec Sheet</a>
    """.format(
        json.dumps(
            {
                "@type": "Product",
                "sku": "0111",
                "gtin14": "12345678900000",
                "brand": {"name": "Maker"},
                "offers": {"availability": "https://schema.org/InStock"},
            }
        )
    )
    got = enrich(url, html, extract_compact_page_evidence(url, html))
    assert got["sku"] == "0111"
    assert got["variants"] == ["4 ft"]
    assert got["specs"] == ["Material: Steel"]
    assert got["spec_sheet"] == "https://example.org/product/sheet.pdf"
    assert len(got["documents"]) == 2
    assert got["gtin"] == ["12345678900000"]
    assert got["manufacturer"] == ["Maker"]
    assert got["lifecycle"] == ["InStock"]
    assert got["image"] == "https://example.org/a.jpg"


def test_no_guess():
    url = "https://example.org/product/foo123"
    html = '<a href="manual.pdf">User manual</a><table><tr><td>Price</td><td>$40</td></tr></table>'
    got = enrich(url, html, extract_compact_page_evidence(url, html))
    assert not got["sku"] and not got["spec_sheet"] and not got["specs"]


def test_pdf():
    fields = pdf_fields("""SKU: 0001
Product name: Switch
Description: Three poles
Image: https://example.org/a.png
Data sheet: https://example.org/b.pdf
Voltage     230 V
Manufacturer: Maker
GTIN: 000000000001
Category: Circuit breakers
Series: M
Options: A or B
Weight: 20 kg
Finish: Clear
ETIM 9.0: EC000001
EF000001: 6 mm
UNSPSC: 00000001
Certification: UL
Manual: https://example.org/man.pdf
MOQ: 2
Availability: discontinued""")
    assert len(fields) == 20
    assert fields["sku"] == "0001"
    assert "Voltage: 230 V" in fields["specs"]
    assert "sku" not in pdf_fields("SKU: A1\nSKU: B2")
    assert not pdf_fields("ETIM: see next page\nPrice: $99\nSize: Choose an option 4ft Clear")
