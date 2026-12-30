"""The gate keeps 08 closed until the discovery map was followed (rule 2.8)."""

import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "_tools"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True, check=False)


def test_selftest() -> None:
    assert run(str(TOOLS / "follow_map.py"), "selftest").returncode == 0


def test_cache_only_leaves_unread_sheets_open(tmp_path, monkeypatch, capsys):
    from _tools import follow_map

    def unexpected_fetch(*args):
        raise AssertionError("unread PDF was fetched")

    product = "https://a.com/1"
    sheet = "https://a.com/1.pdf"
    route = {"rank": 1, "field": "order_code", "source": "spec sheet text"}
    monkeypatch.setattr(follow_map, "routes", lambda ws: {"order_code": [route]})
    monkeypatch.setattr(follow_map, "products", lambda ws: [product])
    monkeypatch.setattr(
        follow_map, "documents", lambda ws: [(sheet, {"type": "spec_sheet"}, {product})]
    )
    monkeypatch.setattr(follow_map, "settings", lambda ws, plan: {})
    monkeypatch.setattr(follow_map, "fetch_texts", unexpected_fetch)
    assert follow_map.docs(tmp_path, cache_only=True) == 0
    assert follow_map.table(follow_map.ledger(tmp_path)) == []
    assert "1 unread documents" in capsys.readouterr().out


def test_gate_ignores_a_pass_when_a_mapped_route_was_skipped(tmp_path: Path) -> None:
    ws = tmp_path / "a.com"
    for s in ("00_worth", "02_discover", "07_links", "08_verify"):
        (ws / s / "output").mkdir(parents=True)
    (ws / "07_links/output/check.md").write_text("pass skipped: no stored rows\n")
    (ws / "02_discover/output/product-urls.txt").write_text("https://a.com/1\n")
    gate = (str(TOOLS / "gate.py"), str(ws / "08_verify"))
    assert run(*gate).returncode == 0  # older workspace without a map
    (ws / "00_worth/output/source-map.csv").write_text(
        "field,rank,source,where,how,coverage,traps,evidence_url\norder_code,1,spec sheet text,,,1/1,,u\n")
    r = run(*gate)
    assert r.returncode == 1 and "map not followed" in r.stdout


def test_link_check_answer_206_counts_as_alive():
    import importlib.util, pathlib
    spec = importlib.util.spec_from_file_location("fm206", pathlib.Path(__file__).parents[1] / "_tools/follow_map.py")
    fm = importlib.util.module_from_spec(spec); spec.loader.exec_module(fm)
    assert fm.is_alive({"status": 206}) and fm.is_alive({"status": "200"}) and fm.is_alive({})
    assert not fm.is_alive({"status": 404}) and not fm.is_alive({"status": 403})


def test_documents_accepts_a_page_count_under_pages(tmp_path, monkeypatch):
    from _tools import follow_map

    monkeypatch.setattr(follow_map, "replays", lambda ws: [])
    f = follow_map.out(tmp_path, "00_worth")
    f.mkdir(parents=True, exist_ok=True)
    doc = {"url": "https://a.com/1.pdf", "pages": 4, "products": ["https://a.com/1"]}
    (f / "documents.json").write_text(__import__("json").dumps([doc]))
    assert [(u, p) for u, _, p in follow_map.documents(tmp_path)] == [("https://a.com/1.pdf", {"https://a.com/1"})]
