"""ICM layout: learned site knowledge is tracked in _shared/; caches stay in runs/_cache."""

import shutil
import subprocess
import sys
from pathlib import Path

from catalog_skills import domain_memory, etim_taxonomy, site_playbook, site_survey, spec_resolve

REPO_ROOT = Path(__file__).resolve().parents[1]
SHARED = REPO_ROOT / "_shared"


def test_factory_defaults_live_in_shared_and_caches_stay_ignored() -> None:
    assert SHARED / "domain-profiles.json" == domain_memory.DEFAULT_DOMAIN_MEMORY_PATH
    assert etim_taxonomy.default_taxonomy_cache() == SHARED / "etim-taxonomy.json"
    assert Path("_shared/spec_rules.json") == spec_resolve.DEFAULT_RULES
    assert not hasattr(site_playbook, "DEFAULT_DIR")
    assert "manufacturers/<slug>/03_survey/output" in (site_survey.__doc__ or "")
    assert REPO_ROOT / "runs" / "_cache" == domain_memory.DEFAULT_CACHE_DIR


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-I", *args], capture_output=True, text=True, cwd=REPO_ROOT, check=False
    )


def test_gate_stops_until_previous_stage_passes(tmp_path: Path) -> None:
    ws = tmp_path / "maker"
    shutil.copytree(REPO_ROOT / "_templates" / "manufacturer", ws)
    gate = str(REPO_ROOT / "_tools" / "gate.py")
    assert _run(gate, str(ws / "00_worth")).returncode == 0
    assert _run(gate, str(ws / "01_scope")).returncode == 1
    out = ws / "00_worth" / "output"
    (out / "check.md").write_text("pass funded sample\n")
    stop = _run(gate, str(ws / "01_scope"))
    assert stop.returncode == 1 and "unfinished: A1" in stop.stdout  # pass alone is not enough
    blank = (ws / "00_worth" / "discovery-checklist.md").read_text(encoding="utf-8")
    items = [x for x in blank.splitlines() if x.startswith("- [ ] ")]
    ticked = [x.replace("[ ]", "[x]") + " => worth.md: seen" for x in items]
    copy = out / "discovery-checklist.md"
    copy.write_text("\n".join(ticked))
    assert _run(gate, str(ws / "01_scope")).returncode == 1  # evidence file does not exist
    (out / "worth.md").write_text("x\n")
    copy.write_text("\n".join(line for line in ticked if not line.startswith(("- [x] F7 ", "- [x] F8 "))))
    missing = _run(gate, str(ws / "01_scope"))
    assert missing.returncode == 1 and "F7" in missing.stdout and "F8" in missing.stdout
    copy.write_text("\n".join(ticked[1:]))
    assert "unfinished: A1." in _run(gate, str(ws / "01_scope")).stdout  # deleted line
    copy.write_text("\n".join([items[0].replace("[ ]", "[n/a]") + " =>", *ticked[1:]]))
    assert _run(gate, str(ws / "01_scope")).returncode == 1  # n/a without a reason
    copy.write_text("\n".join([items[0].replace("[ ]", "[n/a]") + " => new host", *ticked[1:]]))
    assert _run(gate, str(ws / "01_scope")).returncode == 0
    assert _run(gate, str(ws / "02_discover")).returncode == 1  # 01 not run
    (ws / "01_scope" / "output" / "check.md").write_text("pass\n")
    assert _run(gate, str(ws / "02_discover")).returncode == 0
    (ws / "02_discover" / "output" / "check.md").write_text("fail: blocked 403 at rung 1\n")
    stop = _run(gate, str(ws / "03_survey"))
    assert stop.returncode == 1
    assert "blocked 403" in stop.stdout


def test_every_link_and_contract_input_resolves() -> None:
    for root in (".", ".agents/skills"):
        res = _run("_tools/links.py", root, "--skip", "runs")  # runs/ is product, not tree
        assert res.returncode == 0, res.stdout
