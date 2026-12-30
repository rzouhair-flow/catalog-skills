import csv
import json

import pytest
from _tools import discovery_report as report
from _tools import gate, method_grade, product_fields


def product():
    return {
        "url": "https://example.org/p",
        "variant": "single",
        "fields": {
            "name": ["Breaker"],
            "sku": ["001"],
            "description": ["Two poles"],
            "image": ["https://example.org/a.jpg"],
            "spec_sheet": ["https://example.org/a.pdf"],
            "specs": ["Current: 10 A"],
        },
    }


@pytest.mark.parametrize("key", product_fields.REQUIRED)
def test_field_cannot_be_omitted(key):
    row = product()
    assert not product_fields.check_rows([row])
    del row["fields"][key]
    assert key in product_fields.check_rows([row])
    row["fields"][key] = []
    assert key in product_fields.check_rows([row])
    row["missing_fields"] = {key: "not printed on page"}
    assert not product_fields.check_rows([row])


@pytest.mark.parametrize("stage", ["05_check_12", "06_run"])
def test_gate_checks_saved_rows(tmp_path, stage):
    (tmp_path / "00_worth").mkdir()
    out = tmp_path / stage / "output"
    out.mkdir(parents=True)
    (out / "check.md").write_text("pass")
    row = product()
    path = out / ("caaa.json" if stage == "06_run" else "example.org.json")
    path.write_text(json.dumps({"results": [row]}))
    assert gate.verdict(out.parent) == "pass"
    row["fields"]["spec_sheet"] = [row["url"]]
    path.write_text(json.dumps({"results": [row]}))
    assert "invalid spec_sheet" in gate.verdict(out.parent)


def test_discovery_requires_both_sources(tmp_path):
    out = tmp_path / "00_worth/output"
    report.init(out)
    with pytest.raises(FileExistsError):
        report.init(out)
    assert len(report.read(out / "fields.csv")) == 40
    assert set(product_fields.REQUIRED) <= set(report.FIELDS)
    (out / "check.md").write_text("pass")
    assert gate.verdict(out.parent) != "pass"
    url = "https://example.org/p"
    (out / "products.txt").write_text("".join(f"{url}/{i:03d}\n" for i in range(300)))
    report.sample(out)
    url = (out / "sample.txt").read_text().splitlines()[0]
    with (out / "fields.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(report.COLUMNS)
        for k in report.FIELDS:
            w.writerow([k, "page", 30, 30, "provides", url, url + "/asset", ""])
            w.writerow([k, "pdf", 0, 0, "no_document", url, "", "No PDF available for inspection"])
    (out / "source-map.csv").write_text(
        "field,source,evidence_url\n" + "".join(f"{k},page,{url}\n" for k in report.FIELDS)
    )
    text, errors = report.render(out)
    assert not errors
    assert text.count("[x]") == 40
    path = out / "field-report.md"
    path.write_text(text)
    assert gate.verdict(out.parent) == "pass"
    path.write_text("old")
    bulk = tmp_path / "06_run/output"
    bulk.mkdir(parents=True)
    assert gate.gate(bulk.parent) == 1
    with pytest.raises(SystemExit, match="stale"):
        method_grade.chunk(None, None, bulk / "caaa.json", None)
    csvpath = out / "fields.csv"
    csvpath.write_text(
        "".join(
            line
            for line in csvpath.read_text().splitlines(True)
            if not line.startswith("gtin,pdf,")
        )
    )
    assert "gtin pdf not checked" in report.check(out)


@pytest.mark.parametrize(
    "found,n,status,reason,valid",
    [
        ("0", "30", "never", "checked all tabs", True),
        ("0", "2", "never", "checked", False),
        ("1", "4", "sometimes", "", False),
        ("1", "4", "sometimes", "some pages lack data", True),
        ("2", "1", "provides", "", False),
        ("0", "0", "no_document", "missing", False),
        ("0", "5", "click_only", "", False),
        ("0", "5", "blocked", "timeout", False),
    ],
)
def test_report_counts(found, n, status, reason, valid):
    row = dict(
        zip(
            report.COLUMNS,
            [
                "name",
                "page",
                found,
                n,
                status,
                "https://example.org/p",
                "item" if found != "0" else "",
                reason,
            ],
            strict=True,
        )
    )
    assert (not report.validate(row)) == valid
    for key in ("evidence_url", "example") if found != "0" else ("evidence_url",):
        assert report.validate({**row, key: ""})


def test_discovered_fields_must_be_captured():
    row = product()
    assert "gtin" in product_fields.check_rows([row], published={"gtin"})
    row["fields"]["gtin"] = []
    row["missing_fields"] = {"gtin": "not published"}
    assert "gtin" in product_fields.check_rows([row], sample=True, published={"gtin"})


def test_all_product_links():
    html = '<img src="/a"><img src="/b"><a href="/1"></a><a href="/2"></a>'
    data = method_grade.extract(
        html,
        {
            "image": {"css": "img", "attr": "src"},
            "spec_sheet": {"css": "a", "attr": "href"},
        },
    )
    assert data["image"] == ["/a", "/b"]
    assert data["spec_sheet"] == ["/1", "/2"]


def test_no_silent_sample_loss():
    row = product()
    row["fields"]["specs"] = []
    row["missing_fields"] = {"specs": "no value returned by extractor"}
    assert "specs" in product_fields.check_rows([row], sample=True)
    row["missing_fields"]["specs"] = "not published"
    assert not product_fields.check_rows([row], sample=True)
    assert product_fields.check_rows([{"variant": None}], sample=True)


def test_all_row_readiness(tmp_path):
    inventory = tmp_path / "02_discover/output/product-urls.txt"
    inventory.parent.mkdir(parents=True)
    out = tmp_path / "06_run/output"
    out.mkdir(parents=True)
    first = product()
    del first["fields"]["image"]
    assert not product_fields.check_rows([first], sample=True, published={"image"})
    second = product()
    second["url"] += "2"
    inventory.write_text(first["url"] + "\n" + second["url"])
    (out / "caaa.json").write_text(json.dumps({"results": [first]}))
    assert product_fields.audit_workspace(tmp_path, []) == 1
    path = out / "caab.json"
    path.write_text(json.dumps({"results": [second]}))
    assert product_fields.audit_workspace(tmp_path, []) == 0
    saved = json.loads((out / "readiness.json").read_text())
    assert saved["complete"] == 2
    assert saved["fields"]["image"] == {"missing": 1, "valid": 1, "invalid": 0}
    second["fields"]["sku"] = []
    second["missing_fields"] = {"sku": "not published"}
    second["fields"]["specs"] = ["unknown"]
    path.write_text(json.dumps({"results": [second, first, None]}))
    (out / "caac.json").write_text("{")
    assert product_fields.audit_workspace(tmp_path, []) == 1
    saved = json.loads((out / "readiness.json").read_text())
    assert saved["duplicate_rows"] == saved["malformed"] == 1
    assert saved["bad_files"] == ["caac.json"]
    assert saved["fields"]["sku"]["missing"] == saved["fields"]["specs"]["invalid"] == 1


@pytest.mark.parametrize(
    "spec",
    [
        "Size: Choose an option 4ft Clear",
        "Price: $10",
        "availability: In stock",
        "list_price_usd: 10.00",
        "order_number: 50449-AL",
        "model: 51330-AL",
        "Selected: BLT",
    ],
)
def test_store_fields_fail_readiness(tmp_path, spec):
    row = product()
    row["fields"]["specs"] = [spec]
    example = dict(
        field="specs",
        source="page",
        found="1",
        sampled="1",
        verdict="provides",
        evidence_url=row["url"],
        example=spec,
        reason="",
    )
    assert report.validate(example) == "expected a technical specification"
    inventory = tmp_path / "02_discover/output/product-urls.txt"
    inventory.parent.mkdir(parents=True)
    inventory.write_text(row["url"])
    path = tmp_path / "rows.json"
    path.write_text(json.dumps({"results": [row]}))
    result = product_fields.audit(tmp_path, [path])
    assert result["fields"]["specs"]["invalid"] == 1
    assert not result["ready_for_ingestion"]
