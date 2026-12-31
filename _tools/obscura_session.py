"""Measure native Obscura behavior without exporting session data."""

import asyncio
import tempfile
import time
from copy import copy
from pathlib import Path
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


async def compare(run, pw, url, gap, extract, hold_error, *, proxy=None):
    """Launch the control alongside the warm load after clean Chrome succeeds."""
    control = None
    args = (pw, url, gap, extract, hold_error)
    hold = asyncio.Event()

    def start_control():
        nonlocal control
        if control is None and not hold.is_set():
            control = asyncio.create_task(
                run(
                    1,
                    measure,
                    *args,
                    proxy=proxy,
                    user_agent=pool.browser_mcp.BASELINE_UA,
                    hold=hold,
                )
            )

    try:
        primary = await run(1, measure, *args, proxy=proxy, on_clean=start_control, hold=hold)
        baseline = await control if control is not None else None
        return primary, baseline
    finally:
        if control is not None:
            if not control.done():
                control.cancel()
            await asyncio.gather(control, return_exceptions=True)


async def measure(
    pw,
    url,
    gap,
    extract,
    hold_error,
    *,
    proxy=None,
    user_agent=pool.browser_mcp.OBSCURA_UA,
    on_clean=None,
    hold=None,
):
    if hold is None:
        hold = asyncio.Event()
    trials, result, best = await _session(
        pw, url, gap, extract, hold_error, user_agent, proxy, on_clean, hold
    )
    failure = trials[-1].get("error")
    if failure in {"render_error", "obscura_panic"}:
        # A broken browser cannot supply a warm session. Restart once from clean.
        await asyncio.sleep(gap)
        trials, result, best = await _session(
            pw, url, gap, extract, hold_error, user_agent, proxy, on_clean, hold
        )
        trials[0]["restart_after"] = failure
    return trials, result, best


async def _session(pw, url, gap, extract, hold_error, user_agent, proxy, on_clean, hold):
    trials = []
    results = []
    cache = copy(pool.import_browser_pages.f)
    with tempfile.TemporaryFile() as err, tempfile.TemporaryDirectory() as tmp:
        cache.cache = Path(tmp)
        try:
            async with AsyncExitStack() as stack:
                page = (
                    await pool.open_pages(
                        pw, stack, "obscura", 1, proxy, err, user_agent=user_agent
                    )
                )[0]
                for mode in ("clean", "warm"):
                    if trials:
                        await asyncio.sleep(gap)
                    if hold.is_set():
                        raise hold_error("browser rate limit")
                    trial = {"mode": mode, "start": time.time(), "hydration": mode == "warm"}
                    trials.append(trial)
                    trial["cookies_before"] = len(await page.context.cookies([url]))
                    status = await pool.capture(
                        page,
                        url,
                        hold,
                        cache=cache,
                        readiness=mode == "warm",
                        complete=lambda html: not missing(extract(url, html)),
                    )
                    trial.update(outcome=status, end=time.time())
                    if hold.is_set() or status.startswith("hold"):
                        raise hold_error(status)
                    if status in ("HTTP 401", "HTTP 403", "challenge"):
                        raise PermissionError(status)
                    if status != "saved":
                        trial["error"] = "incomplete"
                        break
                    trial.update(await profile(page, url))
                    if trial["native"]["ua"] != user_agent:
                        trial["error"] = "render_error"
                        trial["cause"] = "UserAgentMismatch"
                        break
                    html = cache._path(url, ".html").read_text()
                    result = extract(url, html)
                    trial.update(status=200, title=result["title"], missing=missing(result))
                    results.append(result)
                    if mode == "clean" and on_clean:
                        on_clean()
        except (hold_error, PermissionError):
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
