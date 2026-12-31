import asyncio
import json
from types import SimpleNamespace

import pytest
from _tools import browser_pool as pool


@pytest.fixture
def pages(monkeypatch, tmp_path):
    monkeypatch.setattr(pool.import_browser_pages.f, "cache", tmp_path)
    opened = []

    async def launch(pw, stack, engine, tabs, proxy, stderr):
        index = len(opened)
        opened.append(index)
        await asyncio.sleep(0)
        assert len(opened) == 2
        return [SimpleNamespace(index=index, is_closed=lambda: False) for _ in range(tabs)]

    monkeypatch.setattr(pool, "open_pages", launch)


async def test_balance_heartbeat_and_unique_claims(pages, monkeypatch, capsys):
    monkeypatch.setattr(pool, "INTERVAL", 0.01)
    seen = []
    drained = asyncio.Event()

    async def save(page, url, hold, *args):
        seen.append((page.index, url))
        if page.index == 0:
            await asyncio.wait_for(drained.wait(), timeout=1)
        elif url == "9":
            await asyncio.sleep(0.03)
            drained.set()
        else:
            await asyncio.sleep(0)
        return "saved"

    monkeypatch.setattr(pool, "capture", save)
    urls = list(map(str, range(10)))
    assert await pool.run(None, urls * 2, 2, 2, 0, "chromium", None) == 0
    assert [url for _, url in seen] == urls
    assert [index for index, _ in seen] == [0, 0] + [1] * 8
    logs = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
    assert logs[1]["active_loads"] == 4
    assert any(row["event"] == "heartbeat" and row["active_browsers"] == 2 for row in logs)


async def test_shared_gap_and_hold(pages, monkeypatch):
    starts = []

    async def save(page, url, hold, *args):
        starts.append(asyncio.get_running_loop().time())
        if len(starts) == 2:
            hold.set()
            return "hold"
        return "saved"

    monkeypatch.setattr(pool, "capture", save)
    assert await pool.run(None, ["a", "b", "c"], 2, 1, 0.02, "obscura", None) == 2
    assert len(starts) == 2
    assert starts[1] - starts[0] >= 0.019


async def test_cache_and_retry_after(pages):
    url = "https://maker.test/product"

    class Page:
        async def goto(self, target, **kwargs):
            self.url = target
            return SimpleNamespace(status=200, headers=self.headers)

        async def wait_for_timeout(self, ms):
            pass

        async def content(self):
            return "<html>SKU</html>"

    page = Page()
    hold = asyncio.Event()
    page.headers = {"retry-after": "60"}
    assert "hold" in await pool.capture(page, url, hold)
    assert hold.is_set() and not pool.import_browser_pages.cached(url)
    hold.clear()
    page.headers = {"content-type": "text/html"}
    assert await pool.capture(page, url, hold) == "saved"
    assert pool.import_browser_pages.cached(url)
    assert await pool.run(None, [url], 2, 1, 0, "obscura", None) == 0


async def test_trial_and_obscura_panic(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(pool.import_browser_pages.f, "cache", tmp_path / "cache")
    panic = False

    class Page:
        async def goto(self, url, **kwargs):
            self.url = url
            await asyncio.sleep(0.01)
            return SimpleNamespace(status=200, headers={"content-type": "text/html"})

        def locator(self, selector):
            return self

        async def inner_text(self, **kwargs):
            return f"Widget {self.url[-1]}"

        async def wait_for_timeout(self, ms):
            pass

        async def content(self):
            return f'<div class="product_meta"><span class="sku">SKU-{self.url[-1]}</span></div>'

        def is_closed(self):
            return False

    async def launch(pw, stack, engine, tabs, proxy, stderr):
        if panic:
            stderr.write(b"layout thread panicked")
        return [Page()]

    monkeypatch.setattr(pool, "open_pages", launch)
    urls = [f"https://maker.test/{i}" for i in range(2)]
    (tmp_path / "capacity-2.csv").write_text(
        "url,sku,name\n" + "".join(f"{url},SKU-{i},Widget {i}\n" for i, url in enumerate(urls))
    )
    assert await pool.run(None, urls, 2, 1, 0, "obscura", None, tmp_path) == 0
    assert pool.host_capacity.trial_passes(tmp_path, 2, set(urls))
    panic = True
    visible = []

    async def fallback(index, tabs, proxy, worker):
        assert not any(pool.import_browser_pages.cached(url) for url in urls)
        visible.append(index)
        await worker(index, Page())

    monkeypatch.setattr(pool.browser_mcp, "visible_worker", fallback)
    assert await pool.run(None, urls, 2, 1, 0, "obscura", None) == 0
    assert sorted(visible) == [0, 1]
    assert "fallback_required" in capsys.readouterr().err
    assert all(pool.import_browser_pages.cached(url) for url in urls)
    panic = False
    assert await pool.run(None, urls, 2, 1, 0, "obscura", None) == 0
    assert all(pool.import_browser_pages.cached(url) for url in urls)


@pytest.mark.parametrize("outcome", ["HTTP 403", "HTTP 401", "challenge", "hold HTTP 429"])
async def test_refusal_never_switches_engine(pages, monkeypatch, outcome):
    async def refusal(*args):
        return outcome

    async def unexpected(*args):
        pytest.fail("must not switch engines on an access refusal")

    monkeypatch.setattr(pool, "capture", refusal)
    monkeypatch.setattr(pool.browser_mcp, "visible_worker", unexpected)
    assert await pool.run(None, ["a"], 2, 1, 0, "obscura", None) == 2


async def test_incomplete_trial_rechecks_full_width_in_visible_mcp(pages, monkeypatch, tmp_path):
    urls = ["https://maker.test/a", "https://maker.test/b"]
    (tmp_path / "capacity-2.csv").write_text(
        "url,sku,name\n" + "".join(f"{url},SKU,Name\n" for url in urls)
    )
    seen = []

    async def capture(page, url, hold, cache, load, expected, *, readiness=False):
        load.update(start=1, end=2, status=200, sku="SKU", name="Name")
        if getattr(page, "visible", False):
            seen.append(url)
            return "verified"
        return "incomplete" if url == urls[0] else "verified"

    async def visible(index, tabs, proxy, worker):
        await worker(index, SimpleNamespace(visible=True))

    monkeypatch.setattr(pool, "capture", capture)
    monkeypatch.setattr(pool.browser_mcp, "visible_worker", visible)
    assert await pool.run(None, urls, 2, 1, 0, "obscura", None, tmp_path) == 0
    assert seen == urls
    assert json.loads((tmp_path / "capacity-2.json").read_text())["engine"] == "visible"


async def test_failed_start_waits_for_peer_cleanup(pages, monkeypatch):
    events = []

    async def launch(pw, stack, engine, tabs, proxy, stderr):
        if not events or events[-1] == "closed":
            events.append("failed")
            raise RuntimeError("failed to launch")
        await asyncio.sleep(0.01)
        stack.callback(events.append, "closed")
        return []

    async def fallback(index, tabs, proxy, worker):
        events.append("visible")

    monkeypatch.setattr(pool, "open_pages", launch)
    monkeypatch.setattr(pool.browser_mcp, "visible_worker", fallback)
    await pool.run(None, ["a"], 2, 1, 0, "obscura", None)
    assert events == ["failed", "closed", "failed", "closed", "visible", "visible"]


async def test_failed_body_keeps_refusal():
    async def goto(*args, **kwargs):
        return SimpleNamespace(status=403, headers={})

    async def content():
        raise TimeoutError

    page = SimpleNamespace(goto=goto, content=content)
    assert await pool.capture(page, "https://maker.test/a", asyncio.Event()) == "HTTP 403"


async def test_visible_redirect_at_snapshot_skips_cache(pages, monkeypatch):
    url = "https://maker.test/product"
    page = pool.browser_mcp.VisiblePage(None, 0)

    async def call(script):
        if "page.goto" in script:
            return {"url": url, "status": 200, "headers": {"content-type": "text/html"}}
        if "page.content()" in script:
            assert "url:page.url()" in script
            return {"url": "https://other.test/", "size": 3}
        return {"text": "SKU"}

    async def skip_wait(delay):
        pass

    monkeypatch.setattr(page, "call", call)
    monkeypatch.setattr(asyncio, "sleep", skip_wait)
    assert await pool.capture(page, url, asyncio.Event()) == "empty_or_redirected"
    assert not pool.import_browser_pages.cached(url)


async def test_first_ready_browser_works_during_peer_startup(monkeypatch):
    started = asyncio.Event()

    async def launch(*args):
        if launch.wait:
            await asyncio.wait_for(started.wait(), 1)
        launch.wait = True
        return [SimpleNamespace(is_closed=lambda: False)]

    launch.wait = False

    async def save(*args):
        started.set()
        return "saved"

    monkeypatch.setattr(pool, "open_pages", launch)
    monkeypatch.setattr(pool, "capture", save)
    assert await pool.run(None, ["a", "b"], 2, 1, 0, "chromium", None) == 0


async def test_navigation_timeout_extends_only_after_failure():
    from unittest.mock import AsyncMock

    page = SimpleNamespace(goto=AsyncMock(side_effect=[TimeoutError(), None]))
    assert await pool.capture(page, "https://maker.test/a", asyncio.Event()) == "no_response"
    assert [c.kwargs["timeout"] for c in page.goto.await_args_list] == [5000, 15000]
