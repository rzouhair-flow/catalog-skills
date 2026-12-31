import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from _tools import gate
from _tools import obscura_session as session
from _tools.discovery.inventory import Hold


@pytest.mark.asyncio
async def test_warm_session(tmp_path, monkeypatch):
    url = "https://example.org/p"
    pool = session.pool
    page = SimpleNamespace(
        context=SimpleNamespace(
            cookies=AsyncMock(
                side_effect=[
                    [],
                    [{"value": "private"}],
                    [{"value": "private"}],
                    [{"value": "private"}],
                ]
            )
        ),
        evaluate=AsyncMock(
            return_value={
                "ua": pool.browser_mcp.OBSCURA_UA,
                "platform": "Win32",
                "locale": "en-US",
                "width": 1280,
                "height": 720,
            }
        ),
    )
    monkeypatch.setattr(pool, "open_pages", AsyncMock(return_value=[page]))
    path = tmp_path / "page.html"
    monkeypatch.setattr(pool.import_browser_pages.f, "_path", lambda *args: path)
    calls = []

    async def capture(p, u, hold, readiness, complete, cache):
        assert p is page and u == url
        assert complete("warm") and not complete("clean")
        calls.append(readiness)
        path.write_text("warm" if readiness else "clean")
        return "saved"

    def extract(u, html):
        return {
            "title": "lamp",
            "fields": dict.fromkeys(session.REQUIRED, html) if html == "warm" else {},
        }

    monkeypatch.setattr(pool, "capture", capture)
    trials, result, best = await session.measure(None, url, 0, extract, Hold)
    assert calls == [False, True] and best == 1 and result["fields"]["sku"] == "warm"
    assert "private" not in json.dumps(trials)
    (tmp_path / "sample.txt").write_text(url)
    (tmp_path / "routes.json").write_text(
        json.dumps(
            {
                "url": url,
                "obscura_selected": best,
                "1": [trials[best]],
                "visible_start": trials[1]["end"] + 1,
            }
        )
    )

    def valid(pair):
        (tmp_path / "obscura.json").write_text(json.dumps({"url": url, "trials": pair}))
        return gate.profile_evidence(tmp_path)

    assert valid(trials)
    clean, warm = trials
    assert not valid([clean])
    assert not valid([warm, clean])
    assert not valid([clean, {**warm, "cookies_before": 0}])
    assert not valid([clean, {**warm, "native": {**warm["native"], "ua": "different"}}])
    assert not valid([clean, {**warm, "end": warm["end"] + 10}])


@pytest.mark.asyncio
async def test_no_retry_on_refusal(monkeypatch):
    page = SimpleNamespace(context=SimpleNamespace(cookies=AsyncMock(return_value=[])))
    monkeypatch.setattr(session.pool, "open_pages", AsyncMock(return_value=[page]))
    capture = AsyncMock(return_value="HTTP 403")
    monkeypatch.setattr(session.pool, "capture", capture)
    with pytest.raises(PermissionError):
        await session.measure(None, "https://example.org/p", 0, None, Hold)
    capture.assert_awaited_once()


@pytest.mark.asyncio
async def test_obscura_restart_is_bounded(monkeypatch):
    launch = AsyncMock(side_effect=RuntimeError("startup"))
    monkeypatch.setattr(session.pool, "open_pages", launch)
    trials, result, best = await session.measure(None, "https://example.org/p", 0, None, Hold)
    assert launch.await_count == 2
    assert not result
    assert trials[best]["restart_after"] == trials[best]["error"] == "render_error"


def test_representative_prefers_sampled_product():
    from _tools.discovery.routes import representative

    urls = ["https://example.org/" + p for p in ("landscape-cart", "linecard", "inspiration/")]
    assert representative(urls, {}) is None
    product = "https://example.org/xyz"
    rows = {product: {"fields": {"sku": "XYZ", "name": "Lamp"}}}
    assert representative([*urls, "https://example.org/about", product], rows) == product


@pytest.mark.asyncio
async def test_hydration_stops_on_ready_or_timeout():
    page = SimpleNamespace(
        evaluate=AsyncMock(side_effect=[False, True]), wait_for_timeout=AsyncMock()
    )
    await session.pool.hydrate_product(page)
    page.wait_for_timeout.assert_awaited_once_with(500)
    page.evaluate = AsyncMock(return_value=False)
    await session.pool.hydrate_product(page)
    assert page.evaluate.await_count == 16


def test_discovery_has_no_robots_throttle(tmp_path):
    from _tools.discovery.inventory import Client

    client = Client("example.org")
    try:
        client.o = tmp_path
        (tmp_path / "robots.txt").write_text(
            "User-agent: Obscura\nDisallow: /blocked\nCrawl-delay: 12\n"
        )
        assert client.allowed("https://example.org/blocked/product")
        assert client.gap == 0
    finally:
        client.c.close()


@pytest.mark.asyncio
async def test_complete_warm_page_skips_extra_wait(monkeypatch, tmp_path):
    import asyncio

    url = "https://example.org/product/lamp"
    page = SimpleNamespace(
        url=url,
        goto=AsyncMock(
            return_value=SimpleNamespace(status=200, headers={"content-type": "text/html"})
        ),
        wait_for_timeout=AsyncMock(),
        content=AsyncMock(return_value="<html><title>Lamp</title></html>"),
    )
    monkeypatch.setattr(session.pool.import_browser_pages.f, "cache", tmp_path)
    hydrate = AsyncMock()
    monkeypatch.setattr(session.pool, "hydrate_product", hydrate)
    for complete in (True, False):
        assert (
            await session.pool.capture(
                page,
                url,
                asyncio.Event(),
                readiness=True,
                complete=lambda html, ready=complete: ready,
            )
            == "saved"
        )
    hydrate.assert_awaited_once_with(page)


@pytest.mark.asyncio
async def test_chrome_first_and_isolated_control_before_visible(tmp_path, monkeypatch):
    from _tools.discovery import inventory, routes

    url = "https://example.org/product/lamp"
    (tmp_path / "sample.txt").write_text(url)
    client = SimpleNamespace(o=tmp_path, gap=0, fetch=lambda u: None)
    pool = session.pool
    chrome = pool.browser_mcp.OBSCURA_UA
    control = pool.browser_mcp.BASELINE_UA
    assert "Chrome/143." in chrome and chrome != control
    order = []
    path = tmp_path / "page.html"
    path.write_text("lamp")
    monkeypatch.setattr(pool.import_browser_pages.f, "_path", lambda *args: path)
    monkeypatch.setattr(routes, "proxy_url", lambda: "disabled")
    monkeypatch.setattr(inventory, "tick", lambda *args: None)

    async def launch(*args, user_agent):
        order.append(user_agent)
        profile = {
            "ua": user_agent,
            "platform": "Win32",
            "locale": "en-US",
            "width": 1280,
            "height": 720,
        }
        return [
            SimpleNamespace(
                context=SimpleNamespace(cookies=AsyncMock(return_value=[])),
                evaluate=AsyncMock(return_value=profile),
            )
        ]

    async def visible(*args):
        assert gate.profile_evidence(tmp_path, compare=True)
        order.append("visible")
        return 0

    def extract(u, html):
        return {"title": html, "fields": {"name": "Lamp", "sku": "SKU"}, "complete": False}

    monkeypatch.setattr(pool, "open_pages", launch)
    monkeypatch.setattr(pool, "capture", AsyncMock(return_value="saved"))
    monkeypatch.setattr(pool, "run", visible)
    await routes.probe(client, {}, url, extract, None, {"url": url})
    assert order == [chrome, control, "visible"]
    assert chrome == pool.browser_mcp.OBSCURA_UA
    order.clear()
    monkeypatch.setattr(pool, "capture", AsyncMock(return_value="HTTP 403"))
    with pytest.raises(PermissionError):
        await routes.probe(client, {}, url, extract, None, {"url": url})
    assert order == [chrome]


@pytest.mark.asyncio
async def test_control_can_overlap_warm_load(monkeypatch):
    import asyncio

    ready = asyncio.Event()

    async def measure(*args, on_clean=None, **kwargs):
        if on_clean:
            on_clean()
            await asyncio.wait_for(ready.wait(), timeout=1)
            return "primary"
        ready.set()
        return "control"

    async def run(width, fn, *args, **kwargs):
        return await fn(*args, **kwargs)

    monkeypatch.setattr(session, "measure", measure)
    assert await session.compare(run, None, "https://example.org", 0, None, Hold) == (
        "primary", "control"
    )
