import shutil
from pathlib import Path
from unittest.mock import patch

from _tools import discovery_report as dr
from _tools import gate
from _tools.discovery import process as job
from _tools.discovery.inventory import out, save


def test_resume(tmp_path, monkeypatch):
    root = Path.cwd()
    r = {"domain": "example.org"}
    h = r["domain"]
    monkeypatch.chdir(tmp_path)
    shutil.copytree(root / "_templates/manufacturer", Path("manufacturers", h))
    Path("_shared").mkdir()
    Path("_shared/known-sites.md").write_text("# Test\n")
    o = out(h)
    gate.prepare(o.parent)
    dr.init(o)
    save(o / "inventory.json", {"reason": "sample queued", "candidates": 1})
    url = "https://" + h + "/product/one"
    (o / "products.txt").write_text(url + "\n")
    (o / "sample.txt").write_text("wrong")
    save(o / "pages.json", {url: {"fields": {"name": "Lamp", "sku": "XYZ"}}})
    save(o / "discovery-state.json", {"reason": "provisional"})
    job.offline(r)
    assert job.read(o / "discovery-state.json")["stage"] == "repair queued"
    assert (o / "sample.txt").read_text().splitlines() == [url]
    assert job.read(o / "gaps.json").keys() == set(gate.unfinished(o.parent))
    assert gate.verdict(o.parent).startswith("fail")
    assert not gate.progress(o.parent)
    assert (o / "before-repair/sample.txt").read_text() == "wrong"
    save(o / "access-hold.json", {"reason": "challenge"})
    with patch.object(job.Client, "fetch", side_effect=AssertionError("held")):
        job.process(r)


def test_retry(tmp_path):
    assert job.retry(tmp_path, "sample", "timeout") == "retry scheduled"
    assert job.retry(tmp_path, "sample", "timeout") == "retry scheduled"
    assert job.retry(tmp_path, "sample", "timeout") == "evidence review"


def test_route_evidence_precedes_tick(tmp_path, monkeypatch):
    import asyncio
    from types import SimpleNamespace

    from _tools.discovery import inventory

    url = "https://example.org/product"
    client = SimpleNamespace(o=tmp_path, fetch=lambda u: (u, b"<title>Lamp</title>"))

    def check(o, key, *args):
        if key == "F2":
            assert job.read(o / "routes.json")["structured"]["scripts"] == 0
            raise StopIterationCheck

    class StopIterationCheck(Exception):
        pass

    monkeypatch.setattr(inventory, "tick", check)
    import pytest

    with pytest.raises(StopIterationCheck):
        asyncio.run(job.routes.probe(client, {}, url, job.extract, None, {"url": url}))


def test_due_before_repairs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    items = [{"domain": h} for h in ("example.org", "example.net", "example.com")]
    for r, state in zip(
        items,
        [{}, {"stage": "repair queued"}, {"stage": "retry scheduled", "next_utc": 5}],
        strict=True,
    ):
        o = out(r["domain"])
        o.mkdir(parents=True)
        save(o / "discovery-state.json", state)
    assert job.retry_order(items, 5) == items[::-1]
    assert job.retry_order(items, 4)[0] == items[1]


def test_url_space_and_real_hold(tmp_path):
    log = tmp_path / "requests.log"
    (tmp_path / "progress.log").write_text("1 F2 invalid 0\n")
    save(tmp_path / "inventory.json", {"reason": "sample queued"})
    save(tmp_path / "access-hold.json", {"reason": "Browser check needs review: ValueError"})
    for line in [
        "429 https://example.org/a ",
        "403 https://example.org/a ",
        "200 https://example.org/a 30",
        "200 https://example.org/a 30 ",
        "200 https://example.org/a Wed, 21 Oct 2026 07:28:00 GMT",
    ]:
        log.write_text("1 200 https://example.org/Viper Spec Sheets.pdf \n2 " + line + "\n")
        assert job.routes.held(tmp_path, {})
        job.restore_false_hold(tmp_path)
        assert (tmp_path / "access-hold.json").exists()
    log.write_text("1 200 https://example.org/Viper Spec Sheets.pdf \n")
    job.restore_false_hold(tmp_path)
    assert (tmp_path / "false-hold-history.json").exists()
    assert not job.held(tmp_path)


def test_command_rechecks_sample_and_respects_holds(tmp_path, monkeypatch):
    from _tools.discovery.__main__ import main, resume

    root = Path.cwd()
    monkeypatch.chdir(tmp_path)
    host = "example.org"
    shutil.copytree(root / "_templates/manufacturer", Path("manufacturers", host))
    o = out(host)
    o.mkdir(exist_ok=True)
    products = [f"https://{host}/product/{n}" for n in range(101)]
    (o / "products.txt").write_text("\n".join(products))
    with patch.object(job, "process") as live:
        assert main([host]) == 0
        assert (o / "sample.txt").read_text().splitlines() == dr.product_sample(products)
        assert len((o / "sample.txt").read_text().splitlines()) == 11
        (o / "sample.txt").write_text("stale")
        assert main([host]) == 0
        assert (o / "sample.txt").read_text().splitlines() == dr.product_sample(products)
        path = o / "discovery-state.json"
        state = job.read(path)
        state.update(stage="retry scheduled", next_utc=job.time.time() + 300)
        save(path, state)
        assert resume(host, 1)["stage"] == "retry scheduled"
        (o / "requests.log").write_text("1 429 https://example.org/product/1 \n")
        assert resume(host, 1)["stage"] == "access hold"
        live.assert_not_called()


def test_live_retry_uses_saved_sample(tmp_path, monkeypatch):
    from _tools.discovery.__main__ import resume

    root = Path.cwd()
    monkeypatch.chdir(tmp_path)
    host = "example.org"
    shutil.copytree(root / "_templates/manufacturer", Path("manufacturers", host))
    o = out(host)
    o.mkdir(exist_ok=True)
    (o / "robots.txt").write_text("User-agent: *\nAllow: /\n")
    url = "https://example.org/product/a"
    (o / "products.txt").write_text(url + "\n")
    with (
        patch.object(job.Client, "fetch", return_value=(url, b"<title>Lamp</title>")) as fetch,
        patch.object(job.routes, "browser") as browser,
    ):
        state = resume(host, 1)
        fetch.assert_called_once_with(url)
        browser.assert_awaited_once()
        assert state["stage"] == "evidence review"
        assert state["unread"] == 0
        assert gate.checklist_state(o.parent)["F2"] == "verified"
        assert gate.unfinished(o.parent)
