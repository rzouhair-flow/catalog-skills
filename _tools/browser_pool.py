"""Capture approved, single-host HTML inventories before offline playbook replay."""

import argparse
import asyncio
import json
import math
import os
import subprocess
import sys
from collections import Counter, deque
from contextlib import AsyncExitStack
from pathlib import Path
from urllib.parse import urlsplit

from catalog_skills.domain_memory import is_cloudflare_or_waf_html
from catalog_skills.site_playbook_html import HTML_TYPES

if __package__:
    from . import browser_mcp, import_browser_pages
else:
    import browser_mcp
    import import_browser_pages

INTERVAL = 15 * 60


async def open_pages(pw, stack, engine, tabs, proxy):
    if engine == "obscura":
        if not browser_mcp.binary():
            raise RuntimeError("Run bash setup/install-obscura.sh")
        endpoint = await asyncio.to_thread(stack.enter_context, browser_mcp.serve(proxy))
        browser = await pw.chromium.connect_over_cdp(endpoint)
    else:
        browser = await pw.chromium.launch(proxy={"server": proxy} if proxy else None)
    stack.push_async_callback(browser.close)
    context = browser.contexts[0] if browser.contexts else await browser.new_context()
    return await asyncio.gather(*(context.new_page() for _ in range(tabs)))


async def capture(page, url, hold):
    response = await page.goto(url, wait_until="domcontentloaded", timeout=60000)
    if not response:
        return "no_response"
    status = response.status
    headers = response.headers
    retry = headers.get("retry-after")
    if status == 429 or retry is not None or headers.get("cf-mitigated") == "challenge":
        hold.set()
        return f"hold HTTP {status} Retry-After={retry}"
    if status != 200:
        if status in {403, 503} and is_cloudflare_or_waf_html(await page.content(), status):
            hold.set()
            return "challenge"
        return f"HTTP {status}"
    media = headers.get("content-type", "").split(";")[0].strip().lower()
    if media not in HTML_TYPES or "attachment" in headers.get("content-disposition", "").lower():
        return "non_html"
    await page.wait_for_timeout(1500)
    html = await page.content()
    if import_browser_pages.BLOCK.search(html[:20000]) or is_cloudflare_or_waf_html(html):
        hold.set()
        return "challenge"
    if not html.strip() or urlsplit(page.url).netloc != urlsplit(url).netloc:
        return "empty_or_redirected"
    import_browser_pages.f._store(url, ".html", page.url, 200, html.encode(), media)
    return "saved"


async def run(pw, urls, browsers, tabs, gap, engine, proxy):
    pending = deque(dict.fromkeys(url for url in urls if not import_browser_pages.cached(url)))
    hold = asyncio.Event()
    complete = asyncio.Event()
    counts = Counter()
    busy = Counter()
    saved_by_browser = Counter()
    clock = asyncio.get_running_loop().time
    started = clock()
    next_start = 0.0

    def log(**fields):
        print(
            json.dumps(
                dict(
                    elapsed=round(clock() - started, 2),
                    engine=engine,
                    browsers=browsers,
                    tabs=tabs,
                    active_browsers=len(+busy),
                    active_loads=busy.total(),
                    pending=len(pending),
                    counts=counts,
                    saved_by_browser=saved_by_browser,
                    **fields,
                )
            ),
            file=sys.stderr,
            flush=True,
        )

    async def monitor():
        while not complete.is_set():
            try:
                await asyncio.wait_for(complete.wait(), INTERVAL)
            except TimeoutError:
                log(event="heartbeat")

    async def worker(index, page):
        nonlocal next_start
        while pending and not hold.is_set():
            # Reserve only the next eligible start. Never hold a lock across a navigation.
            wait = next_start - clock()
            if wait > 0:
                await asyncio.sleep(wait)
                continue
            next_start = clock() + gap
            url = pending.popleft()
            busy[index] += 1
            try:
                outcome = await capture(page, url, hold)
            except Exception as exc:
                outcome = type(exc).__name__
            finally:
                busy[index] -= 1
            counts[outcome] += 1
            if outcome == "saved":
                saved_by_browser[index] += 1
            else:
                log(event=outcome, worker=index, key=import_browser_pages.f._path(url, "").name)
            if page.is_closed() and pending and not hold.is_set():
                try:
                    page = await page.context.new_page()
                except Exception as exc:
                    log(event="lost_tab", worker=index, error=type(exc).__name__)
                    return

    log(event="start")
    if pending:
        async with AsyncExitStack() as stack:
            async with asyncio.TaskGroup() as startup:
                pools = [
                    startup.create_task(open_pages(pw, stack, engine, tabs, proxy))
                    for _ in range(browsers)
                ]
            async with asyncio.TaskGroup() as tasks:
                tasks.create_task(monitor())
                async with asyncio.TaskGroup() as loads:
                    for pool_index, pool in enumerate(pools):
                        for page in pool.result():
                            loads.create_task(worker(pool_index, page))
                    await asyncio.sleep(0)
                    log(event="running")
                complete.set()
    log(event="finish")
    return 2 if pending or hold.is_set() or counts.total() != counts["saved"] else 0


async def main():
    from playwright.async_api import async_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--urls", type=Path, required=True)
    parser.add_argument("--engine", choices=["obscura", "chromium"], required=True)
    parser.add_argument("--browsers", type=int, required=True)
    parser.add_argument("--tabs", type=int, default=1)
    parser.add_argument("--gap", type=float, default=2, help="Minimum seconds between host starts")
    args = parser.parse_args()
    if min(args.browsers, args.tabs) < 1 or not math.isfinite(args.gap) or args.gap < 0:
        parser.error("Require positive browser and tab counts and a finite nonnegative gap")
    urls = [line.strip() for line in args.urls.read_text().splitlines() if line.strip()]
    parts = [urlsplit(url) for url in urls]
    if len({p.netloc for p in parts}) != 1 or any(
        not p.hostname or p.username is not None or p.scheme != "https" for p in parts
    ):
        parser.error("Expected one approved HTTPS host without credentials")
    proxy = os.getenv("CATALOG_HTTP_PROXY")
    limit, proxy_count = map(
        int, subprocess.check_output(["bash", "setup/doctor.sh", "--capacity"], text=True).split()
    )
    if args.browsers > limit:
        parser.error(f"Requested {args.browsers} browsers exceeds setup capacity {limit}")
    if proxy and not proxy_count:
        parser.error("Proxy disabled in questionnaire")
    if proxy and urlsplit(proxy).username is not None:
        parser.error("Use a credential-free fixed proxy relay")
    async with async_playwright() as pw:
        return await run(pw, urls, args.browsers, args.tabs, args.gap, args.engine, proxy)


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
