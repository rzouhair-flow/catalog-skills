import asyncio
import json
from types import SimpleNamespace

import pytest
from _tools import browser_pool as pool


@pytest.fixture
def pages(monkeypatch, tmp_path):
    monkeypatch.setattr(pool.import_browser_pages.f, "cache", tmp_path)
    opened = []

    async def launch(pw, stack, engine, tabs, proxy):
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

    async def save(page, url, hold):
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

    async def save(page, url, hold):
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
