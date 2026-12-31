"""Resume representative discovery probes and measured browser trials."""

import asyncio
import contextlib
import csv
import json
import os
import re
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from _tools import browser_pool as pool
from _tools import gate, host_capacity, obscura_session
from _tools import product_fields as pf
from bs4 import BeautifulSoup


def read(path):
    return json.loads(path.read_text()) if path.is_file() else {}


def valid(check, *args):
    try:
        return bool(check(*args))
    except (ValueError, OSError):
        return False


def merge(row, result, source, url):
    fields = row.setdefault("fields", {})
    incoming = result["fields"]
    if fields.get("sku") and incoming.get("sku") and fields["sku"] != incoming["sku"]:
        return
    for key, value in incoming.items():
        if not value or fields.get(key):
            continue
        if not pf.invalid_value(key, value if isinstance(value, list) else [value], url):
            fields[key] = value
            row.setdefault("field_sources", {})[key] = source
    if not row.get("title"):
        row["title"] = result["title"]
    row["complete"] = all(fields.get(k) for k in pf.REQUIRED)
    if fields:
        row.setdefault("source", source)
        row.pop("error", None)


def structured(html):
    soup = BeautifulSoup(html, "lxml")
    scripts = soup.select('script[type="application/ld+json"],script[type="application/json"]')
    parsed = products = 0
    for script in scripts:
        try:
            obj = json.loads(script.get_text())
        except ValueError:
            continue
        parsed += 1
        stack = [obj]
        while stack:
            node = stack.pop()
            if isinstance(node, dict):
                products += node.get("@type") == "Product"
                stack.extend(node.values())
            elif isinstance(node, list):
                stack.extend(node)
    return {
        "scripts": len(scripts),
        "parsed": parsed,
        "product_nodes": products,
        "microdata": len(soup.select("[itemprop]")),
    }


def held(o, record):
    if record.get("held") or record.get("blocked") or record.get("retry"):
        return True
    if any(record.get(k) in (401, 403, 429) for k in ("direct", "proxy")):
        return True
    for b in [*record.get("1", []), record.get("visible", {})]:
        if b.get("blocked") or b.get("retry") or b.get("status") in (401, 403, 429):
            return True
    reason = read(o / "discovery-state.json").get("reason", "")
    if re.search(r"challenge|denied|access hold|rate limit|rate or|nonpublic", reason, re.I):
        return True
    requests = o / "requests.log"
    if requests.exists():
        with requests.open() as log:
            for line in log:
                parts = line.split()
                if len(parts) >= 3 and (
                    parts[1] == "429"
                    or (len(parts) > 3 and not line.rstrip("\r\n").lower().endswith(".pdf "))
                    or (parts[1] in ("401", "403") and not parts[2].endswith("/robots.txt"))
                ):
                    return True
    path = o / "fallback.log"
    if path.exists():
        with path.open() as log:
            for line in log:
                if re.search(r'"event":\s*"(?:hold HTTP|challenge|HTTP (?:401|403|429))', line):
                    return True
    return False


def proxy_url():
    answers = Path("setup/answers.local.yaml")
    if not answers.exists():
        return "unavailable"
    lines = answers.read_text().splitlines()
    if "proxies: no" in lines:
        return "disabled"
    if "proxies: yes" not in lines:
        return "unavailable"
    return os.environ.get("CATALOG_HTTP_PROXY") or "unavailable"


async def probe(a, rows, u, extract, pw, r):
    from .inventory import BLOCK, Hold, save, tick

    o = a.o
    row = rows.setdefault(u, {})
    tick(o, "F9", "routes.json: representative route probes", "/")
    direct = {}
    start = time.monotonic()
    try:
        data = a.fetch(u)
        if data and data[1].lstrip().startswith(b"<"):
            html = data[1].decode(errors="replace")
            r["structured"] = structured(html)
            direct = extract(data[0], html)
            r.update(direct=200, direct_title=direct["title"])
            r["direct_missing"] = obscura_session.missing(direct)
            merge(row, direct, "direct", u)
            save(o / "routes.json", r)
            tick(o, "F2", "routes.json: parsed embedded JSON and counted microdata")
        else:
            r["direct"] = "incomplete"
    except httpx.HTTPError:
        r["direct"] = "unavailable"
    r["direct_seconds"] = time.monotonic() - start
    save(o / "routes.json", r)
    proxy = proxy_url()
    if proxy in ("disabled", "unavailable"):
        r["proxy"] = proxy
    else:
        await asyncio.sleep(a.gap)
        try:
            with (
                httpx.Client(proxy=proxy, timeout=16, trust_env=False) as c,
                c.stream("GET", u) as resp,
            ):
                r["proxy"] = resp.status_code
                if (
                    resp.status_code in (401, 403, 429)
                    or "retry-after" in resp.headers
                    or resp.headers.get("cf-mitigated") == "challenge"
                ):
                    raise Hold("proxy access hold")
                if resp.status_code == 200:
                    body = bytearray()
                    for chunk in resp.iter_bytes(65536):
                        body.extend(chunk)
                        if len(body) > 12000000:
                            raise Hold("oversize proxy response")
                    html = body.decode(errors="replace")
                    if BLOCK.search(html[:20000]):
                        raise Hold("proxy challenge")
                    prox = extract(u, html)
                    r["proxy_title"] = prox["title"]
                    r["proxy_missing"] = obscura_session.missing(prox)
                    merge(row, prox, "proxy", u)
                else:
                    r.update(proxy_status=resp.status_code, proxy="unavailable")
        except (httpx.HTTPError, ValueError):
            r["proxy"] = "unavailable"
    save(o / "routes.json", r)
    save(o / "pages.json", rows)
    await asyncio.sleep(a.gap)
    tick(o, "F12", "Chrome 143 and CatalogSkills comparison", "/")
    tick(o, "F11", "Chrome 143 clean and warm checks", "/")
    trials, result, best = await obscura_session.measure(pw, u, a.gap, extract, Hold)
    proof = {"url": u, "trials": trials}
    save(o / "obscura.json", proof)
    if result:
        # Separate server, no shared cookies or mutation of the Chrome default.
        await asyncio.sleep(a.gap)
        baseline, baseline_result, _ = await obscura_session.measure(
            pw, u, a.gap, extract, Hold, user_agent=pool.browser_mcp.BASELINE_UA
        )
        proof.update(baseline_url=u, baseline=baseline)
        save(o / "obscura.json", proof)
        if baseline_result:
            r["ua_comparison"] = gate.ua_comparison(proof)
    b = trials[best].copy()
    r["1"] = [b]
    r["obscura_selected"] = best
    if result:
        merge(row, result, "obscura", u)
        if not result["complete"]:
            b["error"] = "incomplete"
    if b.get("error"):
        r["fallback"] = "visible"
    save(o / "pages.json", rows)
    await asyncio.sleep(a.gap)
    r["visible_start"] = time.time()
    save(o / "routes.json", r)
    if valid(gate.profile_evidence, o):
        tick(o, "F11", "obscura.json routes.json: native profile and warm session measured")
    else:
        tick(o, "F11", "obscura.json routes.json: session verification incomplete", "!")
    if valid(gate.profile_evidence, o, True):
        tick(o, "F12", "obscura.json routes.json: Chrome and CatalogSkills timing and field gaps")
    else:
        tick(o, "F12", "obscura.json routes.json: comparison incomplete", "!")
    if await pool.run(pw, [u], 1, 1, a.gap, "visible", None):
        if held(o, r):
            raise Hold("visible access hold")
        return
    vis = extract(u, pool.import_browser_pages.f._path(u, ".html").read_text())
    r["visible"] = {"error": False, "blocked": False, "title": [vis["title"]]}
    r["visible_missing"] = obscura_session.missing(vis)
    r["visible_gains"] = sorted(set(obscura_session.missing(result)) - set(r["visible_missing"]))
    r["obscura_rendered"] = bool(result and result["title"] and result["title"] == vis["title"])
    r["capacity_engine"] = "visible"
    if (
        r["obscura_rendered"]
        and not r["visible_gains"]
        and all(
            result["fields"].get(k) and result["fields"][k] == vis["fields"].get(k)
            for k in ("sku", "name")
        )
    ):
        r["capacity_engine"] = "obscura"
    merge(row, vis, "visible", u)
    save(o / "pages.json", rows)
    if direct and vis.get("title"):
        r["comparison"] = {
            key: (
                "missing"
                if not vis["fields"].get(key) and not direct["fields"].get(key)
                else "agree"
                if vis["fields"].get(key) == direct["fields"].get(key)
                else "different"
            )
            for key in (*pf.REQUIRED, "image")
        }
        save(o / "routes.json", r)
        tick(o, "F1", "routes.json: direct and rendered field comparison")
        if direct["complete"] and all(r["comparison"][k] == "agree" for k in pf.REQUIRED):
            r["original_html"] = {
                "skip": "direct HTTP complete and confirmed by visible reference",
                "selected": "direct HTTP",
                "fallback": "visible MCP",
                "gap": a.gap,
                "tabs": 1,
                "representative_seconds": r["direct_seconds"],
            }
            save(o / "routes.json", r)
            tick(o, "F7", "routes.json: complete direct reference, original HTML skip")
    save(o / "routes.json", r)


def representative(eligible, rows):
    """Prefer a sampled model with known identity. Avoid utility and editorial routes."""

    def score(url):
        row = rows.get(url, {})
        fields = row.get("fields", {})
        return (
            bool(fields.get("sku") and fields.get("name")),
            bool(fields.get("spec_sheet") or fields.get("specs")),
            bool(re.search(r"/(?:products?|models?|sku)/", urlsplit(url).path, re.I)),
            bool(fields.get("name")),
            not row.get("complete"),
        )

    candidates = [u for u in eligible if gate.product_route(u)]
    return max(candidates, key=score, default=None)


async def browser(a, rows, sel, extract, limit):
    from .inventory import Hold, save, tick

    o = a.o
    r = read(o / "routes.json")
    if held(o, r):
        raise Hold("previous access hold")
    eligible = [u for u in sel if u.startswith("https://") and a.allowed(u)]
    if not eligible:
        return
    route_ok = valid(gate.route_evidence, o) and valid(gate.profile_evidence, o, True)
    capacity_ok = valid(host_capacity.capacity, o)
    if route_ok:
        tick(o, "F9", "routes.json fallback.log: verified representative route")
    if capacity_ok:
        tick(o, "F10", "capacity.json: identity and navigation overlap")
    if route_ok and capacity_ok:
        return
    u = r.get("url")
    if not route_ok:
        u = representative(eligible, rows)
        if not u:
            tick(o, "F9", "sample has no eligible product route, review inventory", "!")
            tick(o, "F11", "need a representative product URL", "!")
            tick(o, "F12", "need a representative product URL", "!")
            return
    elif u not in eligible:
        return
    cache = pool.import_browser_pages.f
    previous = cache.cache
    try:
        with (
            tempfile.TemporaryDirectory(dir=o) as tmp,
            (o / "fallback.log").open("a", buffering=1) as log,
            contextlib.redirect_stderr(log),
        ):
            cache.cache = Path(tmp)
            from playwright.async_api import async_playwright

            async with async_playwright() as pw:
                if not route_ok:
                    r = {"url": u}
                    await probe(a, rows, u, extract, pw, r)
                    if valid(gate.route_evidence, o):
                        tick(o, "F9", "routes.json fallback.log: verified representative route")
                    else:
                        tick(o, "F9", "route comparison pending", "!")
                if (
                    capacity_ok
                    or held(o, r)
                    or not r.get("visible")
                    or not valid(gate.profile_evidence, o, True)
                ):
                    return
                picks = [
                    x
                    for x in eligible
                    if urlsplit(x).netloc == urlsplit(u).netloc
                    and all(rows.get(x, {}).get("fields", {}).get(k) for k in ("sku", "name"))
                ]
                if not picks:
                    tick(o, "F10", "need independently verified product identities", "!")
                    return
                engine = r.get("capacity_engine", "visible")
                plan = {"ceiling": min(limit, len(picks)), "selected": None, "trials": []}
                for n in range(1, plan["ceiling"] + 1):
                    plan["trials"].append({"browsers": n})
                    if not valid(host_capacity.trial_passes, o, n, set(picks)):
                        await asyncio.sleep(a.gap)
                        with (o / f"capacity-{n}.csv").open("w", newline="") as f:
                            w = csv.writer(f)
                            w.writerow(["url", "sku", "name"])
                            for x in picks[:n]:
                                fields = rows[x]["fields"]
                                w.writerow([x, fields["sku"], fields["name"]])
                        rc = await pool.run(pw, picks[:n], n, 1, a.gap, engine, None, o)
                        if held(o, r):
                            raise Hold("capacity access hold")
                        if rc:
                            break
                    plan["selected"] = n
                    engine = read(o / f"capacity-{n}.json")["engine"]
                save(o / "capacity.json", plan)
                if valid(host_capacity.capacity, o):
                    tick(o, "F10", "capacity.json: identity and navigation overlap")
                else:
                    tick(o, "F10", "capacity evidence incomplete", "!")
    except Hold as exc:
        r["held"] = str(exc)
        save(o / "routes.json", r)
        raise
    finally:
        cache.cache = previous
