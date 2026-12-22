import json
from zipfile import ZipFile

from catalog_skills.manufacturer_orders import maxilume_catalog_number, maxilume_stock_rows
from catalog_skills.manufacturer_replay import replay

URL = "https://iuseelite.com/product/fixture-1/"
PRODUCT = {
    "source_key": "houston:fixture",
    "dataset": "houston",
    "product_name": "FIXTURE-1",
    "product_url": URL,
    "manufacturer_name": "Maxilume",
}


def stock_page(category="maxilume"):
    return f"""
    <link rel="canonical" href="{URL}">
    <h1 class="product_title">FIXTURE-1</h1>
    <div class="product_meta"><span class="posted_in">
      <a href="https://iuseelite.com/product-category/{category}/">Maxilume</a>
    </span></div>
    <a href="#stock"><span class="fusion-toggle-heading">
      Fixtures available for Quick Shipping:
    </span></a>
    <div id="stock"><div class="panel-body">
      FIXTURE-1-120 - Up to 8<br>
      FIXTURE-1-277 - Up to 2<br>
      FIXTURE-10-120 - Up to 6<br>
      FIXTURE-1-XX - Up to 4<br>
      FIXTURE-1-SAMPLE is an example
    </div></div>
    """.encode()


def test_maxilume_stock_requires_exact_family_and_brand():
    assert [r["code"] for r in maxilume_stock_rows(PRODUCT, stock_page(), [])] == [
        "FIXTURE-1-120",
        "FIXTURE-1-277",
    ]
    assert not maxilume_stock_rows(PRODUCT, stock_page("fusion"), [])


def test_catalog_field_only_establishes_maxilume_identity():
    doc = {
        "source_url": "https://media.iuseelite.com/specsheet2/fixture-1.pdf",
        "sha256": "digest",
        "kind": "spec_sheet",
    }
    pages = {
        "digest": [
            "FIXTURE-1                        Catalog Number:",
            "                                 FIXTURE-1-120",
            "Sample of Catalog Number: FIXTURE-1-120-TRIM",
        ]
    }
    [evidence] = maxilume_catalog_number(PRODUCT, [doc], pages)
    assert evidence["code"] == "FIXTURE-1-120"
    assert evidence["scope"] == "catalog_identity"


def test_replay_counts_new_codes_and_holds_urls_shared_by_brands(tmp_path):
    archive = tmp_path / "bundle.zip"
    (tmp_path / "fixture-1.html").write_bytes(stock_page())

    def bundle(products, children=()):
        with ZipFile(archive, "w") as target:
            target.writestr("products.jsonl", "".join(json.dumps(p) + "\n" for p in products))
            target.writestr(
                "variant-products.jsonl", "".join(json.dumps(c) + "\n" for c in children)
            )
            target.writestr("documents.jsonl", "")
            target.writestr("document-full-text.jsonl", "")

    bundle([PRODUCT])
    result = replay(archive, ["maxilume"], {}, {}, {"maxilume": tmp_path})
    assert len(result["verified"]) == 2
    assert result["recipes"]["maxilume"]["newly_resolved_records"] == 1

    bundle(
        [PRODUCT],
        [
            {
                "parent_source_key": PRODUCT["source_key"],
                "manufacturer_name": "Maxilume",
                "sku": "FIXTURE-1-120",
            }
        ],
    )
    result = replay(archive, ["maxilume"], {}, {}, {"maxilume": tmp_path})
    assert [row["code"] for row in result["verified"]] == ["FIXTURE-1-277"]
    assert result["recipes"]["maxilume"]["newly_resolved_records"] == 0

    bundle([PRODUCT, {**PRODUCT, "source_key": "houston:fusion", "manufacturer_name": "Fusion"}])
    result = replay(archive, ["maxilume"], {}, {}, {"maxilume": tmp_path})
    assert not result["verified"]
    assert result["recipes"]["maxilume"]["shared_product_urls_held"] == 1
