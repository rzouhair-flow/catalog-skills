"""The gate keeps 08 closed until the discovery map was followed (rule 2.8)."""

import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "_tools"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", *args], capture_output=True, text=True, check=False)


def test_selftest() -> None:
    assert run(str(TOOLS / "follow_map.py"), "selftest").returncode == 0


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
