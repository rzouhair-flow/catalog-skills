"""ICM layout: learned site knowledge is tracked in _shared/; caches stay in runs/_cache."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from _tools import browser_mcp, discovery_report, host_capacity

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
    proof = {
        "B5": "sample.txt",
        "F6": "model-bench.md",
        "F9": "routes.json",
        "F10": "capacity.json",
        "F11": "obscura.json routes.json",
        "F12": "obscura.json routes.json",
        "G1": "fields.csv",
        "G5": "source-map.csv",
        "G6": "source-map.csv",
    }
    ticked = []
    for line in items:
        item = line.split()[3]
        filename = "field-report.md" if item.startswith("P") else proof.get(item, "worth.md")
        ticked.append(line.replace("[ ]", "[x]") + f" => {filename}: seen")
    copy = out / "discovery-checklist.md"
    copy.write_text("\n".join(ticked))
    assert _run(gate, str(ws / "01_scope")).returncode == 1  # evidence file does not exist
    (out / "worth.md").write_text("x\n")
    url = "https://example.org/p"
    (out / "products.txt").write_text("".join(f"{url}/{i:03d}\n" for i in range(300)))
    discovery_report.sample(out)
    url = (out / "sample.txt").read_text().splitlines()[0]
    (out / "fields.csv").write_text(
        ",".join(discovery_report.COLUMNS)
        + "\n"
        + "".join(
            f"{key},{source},30,30,provides,{url},{url}/asset,\n"
            for key in discovery_report.FIELDS
            for source in ("page", "pdf")
        )
    )
    (out / "source-map.csv").write_text(
        "field,source,evidence_url\n"
        + "".join(f"{key},page,{url}\n" for key in discovery_report.FIELDS)
    )
    (out / "model-bench.md").write_text("checked")
    route = {
        "url": url,
        "direct": 200,
        "direct_title": "Lamp",
        "proxy": 200,
        "proxy_title": "Lamp",
        "1": [{"status": 200, "title": "Lamp", "start": 1, "end": 3}],
        "visible": {"title": ["Lamp"], "error": False, "blocked": False},
    }
    (out / "routes.json").write_text(json.dumps(route))
    native = {
        "ua": browser_mcp.OBSCURA_UA,
        "platform": "Win32",
        "locale": "en-US",
        "width": 1280,
        "height": 720,
    }
    clean = {
        "mode": "clean",
        "status": 200,
        "outcome": "saved",
        "native": native,
        "cookies_before": 0,
        "cookies": 1,
        "start": 1,
        "end": 3,
        "missing": [],
        "hydration": False,
    }
    warm = {**clean, "mode": "warm", "cookies_before": 1, "start": 5, "end": 7, "hydration": True}
    control = {**native, "ua": browser_mcp.BASELINE_UA}
    proof = {
        "url": url,
        "trials": [clean, warm],
        "baseline_url": url,
        "baseline": [
            {**load, "native": control, "start": load["start"] + 8, "end": load["end"] + 8}
            for load in (clean, warm)
        ],
    }
    timings = [{"seconds": 2, "missing": []}, {"seconds": 2, "missing": []}]
    route.update(
        obscura_selected=0,
        visible_start=16,
        ua_comparison={"chrome": timings, "catalogskills": timings},
    )
    (out / "routes.json").write_text(json.dumps(route))
    (out / "obscura.json").write_text(json.dumps(proof))
    report, errors = discovery_report.render(out)
    assert not errors
    (out / "field-report.md").write_text(report)
    copy.write_text(
        "\n".join(line for line in ticked if not line.startswith(("- [x] F7 ", "- [x] F8 ")))
    )
    missing = _run(gate, str(ws / "01_scope"))
    assert missing.returncode == 1 and "F7" in missing.stdout and "F8" in missing.stdout
    copy.write_text("\n".join(ticked[1:]))
    assert "unfinished: A1 F10" in _run(gate, str(ws / "01_scope")).stdout  # deleted line
    copy.write_text("\n".join([items[0].replace("[ ]", "[n/a]") + " =>", *ticked[1:]]))
    assert _run(gate, str(ws / "01_scope")).returncode == 1  # n/a without a reason
    copy.write_text("\n".join([items[0].replace("[ ]", "[n/a]") + " => new host", *ticked[1:]]))
    assert "capacity.json" in _run(gate, str(ws / "01_scope")).stdout
    _trial(out, [url])
    (out / "capacity.json").write_text(
        json.dumps(
            {
                "ceiling": 1,
                "selected": 1,
                "trials": [{"browsers": 1}],
            }
        )
    )
    original = copy.read_text()
    copy.write_text(original.replace("[x] F12 ", "[n/a] F12 "))
    assert "unfinished: F12" in _run(gate, str(ws / "01_scope")).stdout
    copy.write_text(original)
    for invalid in (
        {"baseline": []},
        {"baseline_url": url + "/unrelated"},
        {"baseline": [clean, warm]},
    ):
        (out / "obscura.json").write_text(json.dumps({**proof, **invalid}))
        assert "unfinished: F12" in _run(gate, str(ws / "01_scope")).stdout
    (out / "obscura.json").write_text(json.dumps(proof))
    copy.write_text(original.replace("[x] F11 ", "[n/a] F11 "))
    assert "unfinished: F11" in _run(gate, str(ws / "01_scope")).stdout
    copy.write_text(original.replace("obscura.json routes.json: seen", "worth.md: seen"))
    assert "unfinished: F11" in _run(gate, str(ws / "01_scope")).stdout
    copy.write_text(original.replace("routes.json: seen", "worth.md: seen"))
    assert "unfinished: F9" in _run(gate, str(ws / "01_scope")).stdout
    copy.write_text(original)
    (out / "routes.json").write_text("unrelated text")
    assert "unfinished: F9" in _run(gate, str(ws / "01_scope")).stdout
    (out / "routes.json").write_text(json.dumps(route))
    assert _run(gate, str(ws / "01_scope")).returncode == 0
    route["1"][0]["error"] = "obscura_panic"
    route["fallback"] = "visible"
    (out / "routes.json").write_text(json.dumps(route))
    assert "unfinished: F9" in _run(gate, str(ws / "01_scope")).stdout
    trial = out / "capacity-1.json"
    trial.write_text(trial.read_text().replace("obscura", "chromium"))
    assert "unfinished: F9" in _run(gate, str(ws / "01_scope")).stdout
    route.update(direct="timeout", proxy="incomplete")
    (out / "routes.json").write_text(json.dumps(route))
    event = {
        "engine": "visible",
        "event": "visible_capture",
        "status": 200,
        "chars": 1200,
        "url_sha256": "wrong",
    }
    (out / "fallback.log").write_text(json.dumps(event))
    assert "unfinished: F9" in _run(gate, str(ws / "01_scope")).stdout
    event.update(url_sha256=hashlib.sha256(url.encode()).hexdigest())
    (out / "fallback.log").write_text(json.dumps(event))
    (out / "routes.json").write_text(json.dumps(dict(route, direct=403)))
    assert "unfinished: F9" in _run(gate, str(ws / "01_scope")).stdout
    (out / "routes.json").write_text(json.dumps(route))
    assert _run(gate, str(ws / "01_scope")).returncode == 0
    assert _run(gate, str(ws / "02_discover")).returncode == 1  # 01 not run
    (ws / "01_scope" / "output" / "check.md").write_text("pass\n")
    assert _run(gate, str(ws / "02_discover")).returncode == 1
    scope = ws / "01_scope/output"
    steps = scope / "checklist.md"
    (scope / "scope.md").write_text("verified")
    steps.write_text(
        "".join(
            line.replace("[ ]", "[x]") + " => scope.md\n" for line in steps.read_text().splitlines()
        )
    )
    assert _run(gate, str(ws / "02_discover")).returncode == 0
    (ws / "02_discover" / "output" / "check.md").write_text("fail: blocked 403 at rung 1\n")
    stop = _run(gate, str(ws / "03_survey"))
    assert stop.returncode == 1
    assert "blocked 403" in stop.stdout


def test_every_link_and_contract_input_resolves() -> None:
    for root in (".", ".agents/skills"):
        res = _run("_tools/links.py", root, "--skip", "runs")  # runs/ is product, not tree
        assert res.returncode == 0, res.stdout


def _trial(out, urls, **change):
    loads = [
        {
            "worker": i,
            "url": url,
            "status": 200,
            "start": 10,
            "end": 12,
            "result": "verified",
            "sku": f"SKU{i}",
            "name": f"Product {i}",
        }
        for i, url in enumerate(urls)
    ]
    stem = out / f"capacity-{len(urls)}"
    stem.with_suffix(".csv").write_text(
        "url,sku,name\n" + "".join(f"{url},SKU{i},Product {i}\n" for i, url in enumerate(urls))
    )
    loads[-1].update(change)
    stem.with_suffix(".json").write_text(json.dumps({"engine": "obscura", "loads": loads}))


def test_capacity_requires_completed_ramp_or_requested_width(tmp_path):
    path = tmp_path / "capacity.json"
    urls = [f"https://maker.test/{i}" for i in range(3)]
    (tmp_path / "products.txt").write_text("\n".join(urls))
    trial = {"browsers": 1}
    plan = {"ceiling": 4, "selected": 1, "trials": [trial]}
    path.write_text(json.dumps(plan))
    _trial(tmp_path, urls[:1])
    with pytest.raises(ValueError, match="unfinished"):
        host_capacity.capacity(tmp_path)
    plan["trials"].append({"browsers": 2})
    _trial(tmp_path, urls[:2], result="timeout")
    path.write_text(json.dumps(plan))
    assert host_capacity.capacity(tmp_path) == 1
    plan.update(requested=3, selected=3, trials=[{"browsers": 3}])
    path.write_text(json.dumps(plan))
    _trial(tmp_path, urls)
    assert host_capacity.capacity(tmp_path) == 3
    for change in ({"worker": 0}, {"url": urls[0]}, {"start": 12, "end": 14}, {"sku": "wrong"}):
        _trial(tmp_path, urls, **change)
        with pytest.raises(ValueError):
            host_capacity.capacity(tmp_path)
    plan["trials"] = [{"browsers": 3, "verified": 3, "result": "clean"}]
    path.write_text(json.dumps(plan))
    with pytest.raises(ValueError, match="measured"):
        host_capacity.capacity(tmp_path)


def test_live_progress_rechecks_completed_items(tmp_path):
    stage = tmp_path / "00_worth"
    stage.mkdir()
    template = "discovery-checklist.md"
    shutil.copy(REPO_ROOT / "_templates/manufacturer/00_worth" / template, stage)
    gate = str(REPO_ROOT / "_tools/gate.py")
    assert _run(gate, str(stage)).returncode == 0
    copy = stage / "output" / template
    proof = copy.parent / "holdings.txt"
    proof.write_text("checked both workspaces")
    text = copy.read_text()
    first = next(line for line in text.splitlines() if line.startswith("- [ ] A1 "))
    text = text.replace(first, first.replace("[ ]", "[x]") + " => holdings.txt: checked")
    text = text.replace("[ ] A2 ", "[/] A2 ").replace("[ ] A3 ", "[!] A3 ")
    copy.write_text(text)
    assert _run(gate, str(stage)).returncode == 0
    assert copy.read_text() == text
    result = _run(gate, "--progress", str(stage))
    assert result.returncode == 0 and "verified=1/" in result.stdout
    assert "active A2" in result.stdout and "blocked A3" in result.stdout
    proof.write_text("")
    result = _run(gate, "--progress", str(stage))
    assert result.returncode == 1 and "invalid A1" in result.stdout
