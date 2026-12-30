import json

from _tools.discovery.field_review import dr, review


def test_review(tmp_path):
    u = "https://example.org/product/1"
    sheet = u + ".pdf"
    (tmp_path / "products.txt").write_text(u)
    dr.sample(tmp_path)
    fields = {
        "sku": "XYZ",
        "name": "Pump",
        "spec_sheet": [sheet],
        "description": "Pump unit",
        "specs": ["Power: 20 W", "Power: 30 W", "SKU: XYZ"],
        "image": [u],
    }
    rows = {u: {"fields": fields}, "https://example.org/stale": {"fields": fields}}
    docs = {sheet: {"text": "XYZ", "fields": {"sku": ["XYZ"]}}}
    proof = review(tmp_path, rows, docs, "verification")
    assert set(proof) == {"G1", "C3", "P1"}
    counts = json.loads((tmp_path / "field-counts.json").read_text())
    assert counts["page"]["spec_labels"] == {"power": 1}
    assert counts["page"]["fields"]["image"] == 0
    assert counts["page"]["read"] == 1
    assert len(dr.read(tmp_path / "fields.csv")) == 40
    assert [r["rank"] for r in dr.read(tmp_path / "source-map.csv") if r["field"] == "sku"] == [
        "1",
        "2",
    ]
    assert dr.check(tmp_path)
    fields["spec_sheet"].append(u + "/missing.pdf")
    assert "P1" not in review(tmp_path, rows, docs, "missing sheet")
    rows[u] = {"error": "timeout"}
    assert set(review(tmp_path, rows, docs, "timeout")) == {"G1"}


def test_no_inventory(tmp_path):
    assert set(review(tmp_path, {}, {}, "no inventory")) == {"G1"}
    assert "missing products.txt" in dr.check(tmp_path)
