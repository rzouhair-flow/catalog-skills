"""Measure native Obscura behavior without exporting session data."""

import asyncio
import tempfile
import time
from contextlib import AsyncExitStack

from . import browser_pool as pool
from .product_fields import REQUIRED


def missing(result):
    return [key for key in REQUIRED if not result.get("fields", {}).get(key)]


async def profile(page, url):
    # Only counts leave the browser session. Never export cookies or storage state.
    values = await page.evaluate("""() => ({
        ua: navigator.userAgent, platform: navigator.platform, locale: navigator.language,
        width: innerWidth, height: innerHeight
    })""")
    return {"native": values, "cookies": len(await page.context.cookies([url]))}


async def measure(pw, url, gap, extract, hold_error, *, user_agent=pool.browser_mcp.OBSCURA_UA):
    trials, result, best = await _session(pw, url, gap, extract, hold_error, user_agent)
    failure = trials[-1].get("error")
    if failure in {"render_error", "obscura_panic"}:
        # A broken browser cannot supply a warm session. Restart once from clean.
        await asyncio.sleep(gap)
        trials, result, best = await _session(pw, url, gap, extract, hold_error, user_agent)
        trials[0]["restart_after"] = failure
    return trials, result, best


async def _session(pw, url, gap, extract, hold_error, user_agent):
    trials = []
    results = []
    hold = asyncio.Event()
    with tempfile.TemporaryFile() as err:
        try:
            async with AsyncExitStack() as stack:
                page = (
                    await pool.open_pages(pw, stack, "obscura", 1, None, err, user_agent=user_agent)
                )[0]
                for mode in ("clean", "warm"):
                    if trials:
                        await asyncio.sleep(gap)
                    trial = {"mode": mode, "start": time.time(), "hydration": mode == "warm"}
                    trials.append(trial)
                    trial["cookies_before"] = len(await page.context.cookies([url]))
                    status = await pool.capture(
                        page,
                        url,
                        hold,
                        readiness=mode == "warm",
                        complete=lambda html: not missing(extract(url, html)),
                    )
                    trial.update(outcome=status, end=time.time())
                    if hold.is_set() or status in ("HTTP 401", "HTTP 403", "challenge"):
                        hold.set()
                        raise hold_error("browser access hold")
                    if status != "saved":
                        trial["error"] = "incomplete"
                        break
                    trial.update(await profile(page, url))
                    if trial["native"]["ua"] != user_agent:
                        trial["error"] = "render_error"
                        trial["cause"] = "UserAgentMismatch"
                        break
                    html = pool.import_browser_pages.f._path(url, ".html").read_text()
                    result = extract(url, html)
                    trial.update(status=200, title=result["title"], missing=missing(result))
                    results.append(result)
        except hold_error:
            raise
        except Exception as exc:
            if hold.is_set():
                raise hold_error("browser access hold") from exc
            if not trials:
                trials.append({"mode": "clean", "start": time.time()})
            trials[-1].update(error="render_error", cause=type(exc).__name__, end=time.time())
        err.seek(0)
        if any(b"panic" in line.lower() for line in err):
            trials[-1]["error"] = "obscura_panic"
    if trials[-1].get("error"):
        return trials, {}, len(trials) - 1
    # Prefer the clean load on ties. Do not combine different variants.
    best = min(range(len(results)), key=lambda i: len(trials[i]["missing"]))
    return trials, results[best], best
