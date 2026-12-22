"""_tools/coverage_dashboard.py: totals, firm rollup, junk flagging, priority inputs, HTML embedding."""
import csv
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("cd", ROOT / "_tools" / "coverage_dashboard.py")
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)

PCT = [f"pct_{k}" for k in cd.KEYS]


def write(path, header, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def snapshot(tmp_path):
    d = tmp_path / "2026-12-20"
    d.mkdir()
    full, half = ["100"] * len(PCT), ["50"] * len(PCT)
    write(d / "per-manufacturer.csv", ["catalog_id", "name", "domain", "live_products", *PCT],
          [["1", "Acme", "acme.com", "300", *full], ["2", "Bolt", "bolt.com", "100", *half],
           ["3", "Empty", "e.com", "0", *half]])
    write(d / "per-firm-manufacturer.csv", ["firm", "maker", "match", "catalog_ids", "live_products", *PCT],
          [["FirmA", "Acme", "domain", "1", "300", *full], ["FirmA", "Acme Lighting", "name prefix", "1", "300", *full],
           ["FirmA", "Bolt", "domain", "2", "100", *half], ["FirmB", "Bolt", "domain", "2", "100", *half]])
    write(d / "not-in-catalog.csv", ["firm", "maker", "domain", "why"],
          [["FirmA", "Zeta", "zeta.com", "no catalog row"], ["FirmA", "(COMMISSION ADJUSTMENTS)", "example:x", "no catalog row"],
           ["FirmA", "PHD warehouse", "example:y", "no catalog row"]])
    write(d / "per-firm.csv", ["firm", "line_card_makers", "in_catalog_distinct", "live_products"],
          [["FirmA", "6", "2", "400"], ["FirmB", "1", "1", "100"]])
    return d


def test_totals_skip_makers_without_products(tmp_path):
    data = cd.load(snapshot(tmp_path))
    assert data["total_products"] == 400 and data["total_makers"] == 2
    assert data["overall"]["spec"] == 87.5  # (300*100 + 100*50) / 400


def test_firm_rollup_counts_a_catalog_maker_once(tmp_path):
    firm = next(f for f in cd.load(snapshot(tmp_path))["firms"] if f["name"] == "FirmA")
    assert firm["pct"]["img"] == 87.5  # Acme matched twice, weighted once
    assert firm["not_in_catalog"] == 1 and firm["junk"] == 2


def test_makers_know_which_firms_carry_them(tmp_path):
    makers = {m["name"]: m for m in cd.load(snapshot(tmp_path))["makers"]}
    assert sorted(makers["Bolt"]["firms"]) == ["FirmA", "FirmB"]
    assert makers["Acme"]["score"] == 100.0 and makers["Bolt"]["score"] == 50.0


def test_html_embeds_data_and_dated_label(tmp_path, monkeypatch):
    out = tmp_path / "dash.html"
    monkeypatch.setattr("sys.argv", ["x", str(snapshot(tmp_path)), str(out)])
    cd.main()
    html = out.read_text()
    data = json.loads(re.search(r"const D = (.*?);\nconst F", html, re.S).group(1))
    assert data["snapshot"] == "2026-12-20" and "/*DATA*/" not in html


def test_sub_brands_of_one_catalog_maker_are_one_row(tmp_path):
    rows = cd.load(snapshot(tmp_path))["firm_makers"]["FirmA"]
    acme = [r for r in rows if r["catalog_ids"] == ["1"]]
    assert len(acme) == 1 and acme[0]["name"] == "Acme" and acme[0]["aliases"] == ["Acme Lighting"]
    assert len(rows) == 2


def test_showcase_counts_are_exact_per_maker_and_firm(tmp_path):
    d = snapshot(tmp_path)
    write(d / "per-manufacturer-showcase.csv",
          ["catalog_id", "products", "with_image", "with_spec", "with_etim_class", "with_etim_features",
           "spec_sheets_stored", "images_stored", "pdf_pages"],
          [["1", "300", "300", "120", "200", "10", "5", "0", "9"], ["2", "100", "40", "100", "0", "0", "0", "0", "0"]])
    (d / "showcase-totals.json").write_text(json.dumps({"products": 400, "with_image": 340}))
    data = cd.load(d)
    makers = {m["name"]: m for m in data["makers"]}
    assert makers["Acme"]["have"]["sc_spec"] == 120 and makers["Acme"]["pct"]["sc_spec"] == 40.0
    firm = next(f for f in data["firms"] if f["name"] == "FirmA")
    assert firm["sc_products"] == 400 and firm["have"]["sc_img"] == 340  # Acme once, despite its alias row


def test_no_showcase_file_means_no_showcase_fields(tmp_path):
    data = cd.load(snapshot(tmp_path))
    assert "have" not in data["makers"][0] and "sc_img" not in data["firms"][0]["pct"]
