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
                "ua": "Obscura",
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

    async def capture(p, u, hold, readiness):
        assert p is page and u == url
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
    with pytest.raises(Hold):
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
