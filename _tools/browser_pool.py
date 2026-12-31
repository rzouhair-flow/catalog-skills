"""Capture approved, single-host HTML inventories before offline playbook replay."""

import argparse
import asyncio
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from collections import Counter, deque
from contextlib import AsyncExitStack, ExitStack
from copy import copy
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

from catalog_skills.domain_memory import is_cloudflare_or_waf_html
from catalog_skills.site_playbook_html import HTML_TYPES

if __package__:
    from . import browser_mcp, host_capacity, import_browser_pages
else:
    import browser_mcp
    import host_capacity
    import import_browser_pages

INTERVAL = 15 * 60


async def open_pages(pw, stack, engine, tabs, proxy, stderr, *, user_agent=browser_mcp.OBSCURA_UA):
    if engine == "obscura":
        if not browser_mcp.binary():
            raise RuntimeError("Run bash setup/install-obscura.sh")
        endpoint = await asyncio.to_thread(
            stack.enter_context, browser_mcp.serve(proxy, stderr, user_agent=user_agent)
        )
        browser = await pw.chromium.connect_over_cdp(endpoint)
    else:
        browser = await pw.chromium.launch(proxy={"server": proxy} if proxy else None)
    stack.push_async_callback(browser.close)
    context = browser.contexts[0] if browser.contexts else await browser.new_context()
    return await asyncio.gather(*(context.new_page() for _ in range(tabs)))


async def hydrate_product(page):
    """Reveal lazy product sections without clicking links or submitting forms."""
    for attempt in range(16):
        ready = await page.evaluate(
            r"""(step) => {
            const section = document.querySelector(
                '#specifications, #specs, .product-specifications, #downloads,' +
                '[itemprop="additionalProperty"]'
            );
            if (step === 0 || step === 4) {
                for (const details of document.querySelectorAll('details:not([open])')) {
                    const label = details.querySelector('summary')?.textContent || '';
                    if (/specifications|technical data|product details|downloads/i.test(label))
                        details.open = true;
                }
                if (section) section.scrollIntoView?.();
                else window.scrollTo?.(0, document.body?.scrollHeight || 0);
            }
            return document.readyState === 'complete' &&
                !!document.querySelector('[itemprop="sku"], .sku, [data-sku]') &&
                !!document.querySelector('a[href*=".pdf" i]') &&
                !!section?.textContent?.trim();
        }""",
            attempt,
        )
        if ready:
            return
        await page.wait_for_timeout(500)


async def capture(
    page, url, hold, cache=None, load=None, expected=None, *, readiness=False, complete=None
):
    if load is not None:
        load["start"] = time.time()
    try:
        response = await page.goto(url, wait_until="domcontentloaded", timeout=60000)
    finally:
        if load is not None:
            load["end"] = time.time()
    if not response:
        return "no_response"
    status = response.status
    if load is not None:
        load["status"] = status
    headers = response.headers
    retry = headers.get("retry-after")
    if status == 429 or retry is not None or headers.get("cf-mitigated") == "challenge":
        hold.set()
        return f"hold HTTP {status} Retry-After={retry}"
    if status != 200:
        if status in {403, 503}:
            try:
                body = await page.content()
            except Exception:
                # A failed diagnostic read must preserve the original refusal.
                return f"HTTP {status}"
            if is_cloudflare_or_waf_html(body, status):
                hold.set()
                return "challenge"
        return f"HTTP {status}"
    media = headers.get("content-type", "").split(";")[0].strip().lower()
    if media not in HTML_TYPES or "attachment" in headers.get("content-disposition", "").lower():
        return "non_html"
    if isinstance(page, browser_mcp.VisiblePage):
        await asyncio.sleep(1.5)
    else:
        await page.wait_for_timeout(1500)
    if readiness:
        initial = await page.content()
        if import_browser_pages.BLOCK.search(initial[:20000]) or is_cloudflare_or_waf_html(initial):
            hold.set()
            return "challenge"
        if urlsplit(page.url).netloc != urlsplit(url).netloc:
            return "empty_or_redirected"
        if complete is None or not complete(initial):
            await hydrate_product(page)
            html = await page.content()
        else:
            html = initial
    else:
        html = await page.content()
    if import_browser_pages.BLOCK.search(html[:20000]) or is_cloudflare_or_waf_html(html):
        hold.set()
        return "challenge"
    if not html.strip() or urlsplit(page.url).netloc != urlsplit(url).netloc:
        return "empty_or_redirected"
    if isinstance(page, browser_mcp.VisiblePage):
        print(
            json.dumps(
                {
                    "event": "visible_capture",
                    "engine": "visible",
                    "status": status,
                    "chars": len(html),
                    "url_sha256": hashlib.sha256(url.encode()).hexdigest(),
                }
            ),
            file=sys.stderr,
            flush=True,
        )
    if load is not None:
        body = (
            await page.body_text()
            if isinstance(page, browser_mcp.VisiblePage)
            else await page.locator("body").inner_text(timeout=5000)
        )
        if urlsplit(page.url).netloc != urlsplit(url).netloc:
            return "empty_or_redirected"
        load["sku"] = host_capacity.observation(body, expected[0])
        if not load["sku"]:
            labels = BeautifulSoup(html, "lxml").select(".product_meta .sku")
            if len(labels) == 1 and labels[0].get_text(" ", strip=True) == expected[0]:
                load["sku"] = "Publisher SKU: " + labels[0].get_text(" ", strip=True)
                load["sku_source"] = ".product_meta .sku"
        load["name"] = host_capacity.observation(body, expected[1])
        return "verified" if load["sku"] and load["name"] else "incomplete"
    (cache or import_browser_pages.f)._store(url, ".html", page.url, 200, html.encode(), media)
    return "saved"


async def run(pw, urls, browsers, tabs, gap, engine, proxy, trial_out=None, *, retried=False):
    refs = {}
    loads = []
    if trial_out:
        refs = host_capacity.references(trial_out / f"capacity-{browsers}.csv", browsers)
        evidence = trial_out / f"capacity-{browsers}.json"
        evidence.unlink(missing_ok=True)
        pending = deque(refs)
    else:
        pending = deque(
            dict.fromkeys(
                url for url in urls if engine == "visible" or not import_browser_pages.cached(url)
            )
        )
    batch = list(pending)
    cache = copy(import_browser_pages.f)
    diagnostics = []
    hold = asyncio.Event()
    complete = asyncio.Event()
    recover = []
    denied = False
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
        nonlocal next_start, denied
        while pending and not hold.is_set():
            # Reserve only the next eligible start. Never hold a lock across a navigation.
            wait = next_start - clock()
            if wait > 0:
                await asyncio.sleep(wait)
                continue
            next_start = clock() + gap
            url = pending.popleft()
            load = None
            if trial_out:
                load = {"worker": index, "url": url}
                loads.append(load)
            busy[index] += 1
            try:
                if engine == "obscura" and retried:
                    outcome = await capture(
                        page, url, hold, cache, load, refs.get(url), readiness=True
                    )
                else:
                    outcome = await capture(page, url, hold, cache, load, refs.get(url))
            except Exception as exc:
                outcome = type(exc).__name__
            finally:
                busy[index] -= 1
            if load is not None:
                if outcome == "verified":
                    load["result"] = outcome
                elif outcome == "TimeoutError":
                    load["result"] = "timeout"
                elif outcome.startswith("hold"):
                    load["result"] = "rate_limit"
                elif outcome in ("challenge", "HTTP 401", "HTTP 403"):
                    load["result"] = "block"
                else:
                    load["result"] = "incomplete"
            if outcome in ("HTTP 401", "HTTP 403", "challenge") or outcome.startswith("hold"):
                denied = True
            elif outcome in (
                "incomplete",
                "empty_or_redirected",
                "no_response",
                "TimeoutError",
                "Error",
                "TargetClosedError",
            ):
                recover.append(url)
            counts[outcome] += 1
            if outcome in ("saved", "verified"):
                saved_by_browser[index] += 1
            else:
                log(event=outcome, worker=index, key=import_browser_pages.f._path(url, "").name)
            if trial_out:
                return
            if engine != "visible" and page.is_closed() and pending and not hold.is_set():
                try:
                    page = await page.context.new_page()
                except Exception as exc:
                    log(event="lost_tab", worker=index, error=type(exc).__name__)
                    return

    log(event="start")
    if pending and engine == "visible":
        async with asyncio.TaskGroup() as tasks:
            tasks.create_task(monitor())
            async with asyncio.TaskGroup() as browsers_group:
                for index in range(browsers):
                    browsers_group.create_task(
                        browser_mcp.visible_worker(index, tabs, proxy, worker)
                    )
            complete.set()
    elif pending:
        with ExitStack() as files:
            for _ in range(browsers):
                diagnostics.append(
                    files.enter_context(tempfile.TemporaryFile()) if engine == "obscura" else None
                )
            if engine == "obscura" and not trial_out:
                cache.cache.mkdir(parents=True, exist_ok=True)
                cache.cache = Path(
                    files.enter_context(tempfile.TemporaryDirectory(dir=cache.cache))
                )
            panic = False
            try:
                async with AsyncExitStack() as stack:
                    # Threaded launches must finish registering cleanup before stack exit.
                    pools = await asyncio.gather(
                        *(
                            open_pages(pw, stack, engine, tabs, proxy, log_file)
                            for log_file in diagnostics
                        ),
                        return_exceptions=True,
                    )
                    for pool in pools:
                        if isinstance(pool, BaseException):
                            raise pool
                    async with asyncio.TaskGroup() as tasks:
                        tasks.create_task(monitor())
                        async with asyncio.TaskGroup() as workers:
                            for pool_index, pool in enumerate(pools):
                                for page in pool:
                                    workers.create_task(worker(pool_index, page))
                            await asyncio.sleep(0)
                            log(event="running")
                        complete.set()
            except Exception as exc:
                if engine != "obscura" or counts or hold.is_set():
                    raise
                log(event="obscura_unavailable", error=type(exc).__name__)
                pending.clear()
                panic = True
            finally:
                for stderr in diagnostics:
                    if stderr:
                        stderr.seek(0)
                        if any(b"panic" in line.lower() for line in stderr):
                            log(event="obscura_panic", fallback_required=True)
                            panic = True
            if panic and (hold.is_set() or denied):
                return 2
            if panic:
                recover = batch
            elif engine == "obscura" and not trial_out:
                for file in cache.cache.iterdir():
                    file.replace(import_browser_pages.f.cache / file.name)
    if engine == "obscura" and recover and not denied and not hold.is_set():
        target = "visible" if retried else "obscura"
        log(event="fallback" if retried else "retry", target=target, affected=len(recover))
        await asyncio.sleep(max(0, next_start - clock()))
        retry = urls if trial_out else recover
        result = await run(pw, retry, browsers, tabs, gap, target, proxy, trial_out, retried=True)
        if not trial_out and (pending or counts.total() > counts["saved"] + len(recover)):
            return 2
        return result
    if trial_out:
        evidence.write_text(json.dumps({"engine": engine, "loads": loads}, indent=2))
        if len(loads) != browsers or not host_capacity.trial_passes(trial_out, browsers, set(urls)):
            log(event="trial_failed")
            return 2
    log(event="finish")
    return (
        2
        if pending or hold.is_set() or counts.total() != counts["saved"] + counts["verified"]
        else 0
    )


async def main():
    from playwright.async_api import async_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--urls", type=Path, required=True)
    parser.add_argument("--trial-out", type=Path, help="Write F10 evidence to 00_worth/output")
    parser.add_argument("--engine", choices=["obscura", "chromium", "visible"], required=True)
    parser.add_argument("--browsers", type=int, required=True)
    parser.add_argument("--tabs", type=int, default=1)
    parser.add_argument("--gap", type=float, default=2, help="Minimum seconds between host starts")
    args = parser.parse_args()
    if min(args.browsers, args.tabs) < 1 or not math.isfinite(args.gap) or args.gap < 0:
        parser.error("Require positive browser and tab counts and a finite nonnegative gap")
    urls = [line.strip() for line in args.urls.read_text().splitlines() if line.strip()]
    if args.trial_out:
        if args.tabs != 1:
            parser.error("Use one tab per browser for capacity evidence")
        csv_path = args.trial_out / f"capacity-{args.browsers}.csv"
        urls = list(host_capacity.references(args.urls, args.browsers))
        if not set(urls) <= set((args.trial_out / "products.txt").read_text().splitlines()):
            parser.error("Trial URLs must belong to products.txt")
        if args.urls.resolve() != csv_path.resolve():
            csv_path.write_bytes(args.urls.read_bytes())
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
        return await run(
            pw, urls, args.browsers, args.tabs, args.gap, args.engine, proxy, args.trial_out
        )


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
