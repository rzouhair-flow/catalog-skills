"""Grade a twelve-page browser key or replay its approved recipe."""

import json
import os
import random
import re
import resource
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from threading import Event
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import ProxyHandler, build_opener, proxy_bypass

FIELDS = ["sku", "image", "spec_sheet", "documents", "description", "specs"]
METHODS = ["embedded", "http", "headless", "http_proxy", "headless_proxy"]


def norm(v, url, spec=False):
    if isinstance(v, list):
        return sorted(norm(i, url, spec) for i in v)
    s = " ".join(str(v).split())
    if s.startswith(("/", "http:", "https:")):
        return urljoin(url, s)
    s = s.casefold()
    if spec:

        def unit(m):
            n, u = m.groups()
            scale, base = {
                "cm": (10, "mm"),
                "m": (1000, "mm"),
                "kg": (1000, "g"),
                "kw": (1000, "w"),
            }.get(u, (1, u))
            return f"{float(n.replace(',', '.')) * scale:.12g}{base}"

        s = re.sub(r"(\d+(?:[.,]\d+)?)\s*(mm|cm|kg|kw|m|g|w|v|k|ma|lm|%)\b", unit, s)
    return s


def equal(a, b, f, url):
    if f == "specs":
        return sorted((norm(k, url), norm(v, url, True)) for k, v in a) == sorted(
            (norm(k, url), norm(v, url, True)) for k, v in b
        )
    if f in ("image", "documents", "spec_sheet"):

        def links(x):
            return sorted(urljoin(url, i) for i in (x if isinstance(x, list) else [x]) if i)

        return links(a) == links(b)
    return norm(a, url) == norm(b, url)


def traverse(value, path):
    if not path:
        yield value
        return
    part, *rest = path
    if part == "*" and isinstance(value, (dict, list)):
        for child in value.values() if isinstance(value, dict) else value:
            yield from traverse(child, rest)
    elif isinstance(value, dict) and part in value:
        yield from traverse(value[part], rest)
    elif isinstance(value, list) and part.isdigit() and int(part) < len(value):
        yield from traverse(value[int(part)], rest)


def extract(html, specs, calls=None):
    from lxml.html import fromstring

    root = fromstring(html)
    for item in root.cssselect(specs["exclude"]) if "exclude" in specs else []:
        item.drop_tree()

    def values(s):
        if "call" in s:
            for url, obj in (calls or {}).items():
                if re.search(s["call"], url):
                    yield from traverse(obj, s["path"].split("."))
            return
        for node in root.xpath(s["xpath"]) if "xpath" in s else root.cssselect(s["css"]):
            if "pair" in s:
                pair = [
                    " ".join(x.text_content().strip() for x in node.cssselect(sel))
                    for sel in s["pair"]
                ]
                if pair[0]:
                    yield pair
                continue
            v = (
                node
                if isinstance(node, str)
                else node.get(s["attr"], "")
                if "attr" in s
                else node.text_content().strip()
            )
            if not v or not re.search(s.get("pattern", ""), v):
                continue
            if "path" in s:
                if "prefix" in s:
                    match = re.search(s["prefix"], v)
                    if not match:
                        continue
                    v = v[match.end() :].lstrip()
                obj = json.JSONDecoder().raw_decode(v)[0]
                yield from traverse(obj, s["path"].split("."))
            else:
                yield v.split(s["split"])[-1] if "split" in s else v

    out = {}
    for f in [*FIELDS, "name"]:
        items = [v for v in values(specs[f]) if v] if f in specs else []
        out[f] = items if f in ("documents", "specs") else next(iter(items), "")
    return out


def budget():
    from catalog_skills.capacity import memory

    mem = (memory()[0] - 4) * 1024
    if mem <= 0 or shutil.disk_usage(".").free < 10 * 1024**3:
        raise SystemExit("resource floor")
    return mem


def cpu():
    return sum(sum(resource.getrusage(w)[:2]) for w in (0, -1))


@contextmanager
def session(method, recipe):
    specs = recipe["extractors"]
    calls = {}
    from contextlib import ExitStack

    with ExitStack() as stack:
        page = None
        total = [0]
        proxy_url = os.environ.get("CATALOG_HTTP_PROXY") if method.endswith("_proxy") else None
        if method.endswith("_proxy") and not proxy_url:
            raise SystemExit("missing approved proxy")
        opener = build_opener(ProxyHandler({"https": proxy_url} if proxy_url else {}))
        if method.startswith("head") or method == "headed":
            from playwright.sync_api import sync_playwright

            pw = stack.enter_context(sync_playwright())
            from catalog_skills.playwright_fetch import _playwright_proxy_dict

            proxy = _playwright_proxy_dict(proxy_url)
            browser = pw.chromium.launch(headless=method.startswith("headless"), proxy=proxy)
            stack.callback(browser.close)
            page = browser.new_page(accept_downloads=False)
            if method.startswith("headless"):
                page.route(
                    "**/*",
                    lambda r: (
                        r.abort()
                        if r.request.resource_type in ("media", "image", "font")
                        else r.continue_()
                    ),
                )

            def response(res):
                if (
                    urlsplit(res.url).hostname == urlsplit(page.url).hostname
                    and "json" in res.headers.get("content-type", "")
                    and any(
                        "call" in s and re.search(s["call"], res.url)
                        for group in specs.values()
                        for s in group.values()
                        if isinstance(s, dict)
                    )
                ):
                    calls[res.url] = res.json()

            page.on("response", response)
            cd = page.context.new_cdp_session(page)
            cd.send("Network.enable")
            cd.on(
                "Network.loadingFinished",
                lambda e: total.__setitem__(0, total[0] + e["encodedDataLength"]),
            )
        delay = max(2.0, float(os.environ.get("DELAY", 2)))
        last = [0]

        def read(url, combined=False, reference=False):
            budget()
            parts = urlsplit(url)
            if (
                parts.scheme != "https"
                or not (
                    parts.hostname == recipe["domain"]
                    or (parts.hostname or "").endswith("." + recipe["domain"])
                )
                or parts.username
                or not re.fullmatch(recipe.get("article_path", ".+"), parts.path)
            ):
                raise SystemExit("map non-article before replay")
            time.sleep(max(0, delay + last[0] - time.monotonic()))
            last[0] = time.monotonic()
            if page:
                calls.clear()
                res = page.goto(url, wait_until="domcontentloaded", timeout=60000)
                if res.status >= 400:
                    raise RuntimeError(str(res.status))
                page.wait_for_timeout(1000)
                html = page.content()
            else:
                if proxy_url and proxy_bypass(parts.hostname):
                    raise SystemExit("proxy bypass configured for host")
                with opener.open(url, timeout=30) as res:
                    raw = res.read()
                    total[0] += len(raw)
                    html = raw.decode()
            if re.search(r"<title>[^<]*(captcha|just a moment|access denied)", html, re.I):
                raise RuntimeError("captcha/block")
            dom = extract(html, specs["reference" if reference else "http"], calls)
            if not dom["name"]:
                raise RuntimeError("missing product")
            if reference:
                return dom
            if combined:
                return {"embedded": extract(html, specs["embedded"]), "http": dom}
            return extract(html, specs["embedded"]) if method == "embedded" else dom

        yield read, total


def grade(d, recipe, collect):
    sample = (d / "sample.txt").read_text().splitlines()
    if len(sample) != 12 or len(set(sample)) != 12:
        raise SystemExit("require 12 unique articles")
    stop = Event()

    def probe(m):
        start = time.monotonic()
        before = cpu()
        try:
            if m == "mcp":
                data = collect(d)
                total = [0]
                if not (d / "answer-key.jsonl").exists():
                    raise SystemExit(data)
            else:
                data = []
                with session(m, recipe) as (read, total):
                    for url in sample:
                        if stop.is_set():
                            raise SystemExit("host stopped")
                        data.append(read(url))
        except (Exception, SystemExit):
            stop.set()
            (d / "STOP").touch()
            raise
        elapsed = time.monotonic() - start
        return data, {
            "seconds": elapsed / 12,
            "cpu_cores": (cpu() - before) / elapsed,
            "peak_mb": sum(resource.getrusage(w).ru_maxrss for w in (0, -1))
            / (1024**2 if sys.platform == "darwin" else 1024),
            "bytes": total[0] if m != "mcp" else None,
        }

    methods = [
        "mcp",
        *(m for m in METHODS if not m.endswith("_proxy") or os.getenv("CATALOG_HTTP_PROXY")),
    ]
    with ThreadPoolExecutor(max_workers=len(methods)) as pool:
        jobs = {m: pool.submit(probe, m) for m in methods}
    model, cost = jobs["mcp"].result()
    rows = list(map(json.loads, (d / "answer-key.jsonl").read_text().splitlines()))
    if any(row["human"] for row in rows):
        raise SystemExit("human review")
    out = {"mcp": cost | {"misses": {f: [] for f in FIELDS}}}
    for m in methods[1:]:
        data, cost = jobs[m].result()
        cost["misses"] = {
            f: [
                i
                for i, (row, got) in enumerate(zip(rows, data, strict=True), 1)
                if not equal(row[f], got[f], f, row["url"])
            ]
            for f in FIELDS
        }
        out[m] = cost
    (d / "grade.json").write_text(json.dumps(out, indent=2))
    return model, out


def workers(cost, cap):

    cores = max(0, (os.cpu_count() or 1) - os.getloadavg()[0])
    return min(
        cap, 6, int(budget() / max(1, cost["peak_mb"])), int(cores / max(0.01, cost["cpu_cores"]))
    )


def publish(d, r, out):
    rows = list(map(json.loads, (d / "answer-key.jsonl").read_text().splitlines()))
    recipe = json.loads(r.read_text())
    needed = recipe.get("needed", FIELDS)
    if "sku" not in needed or set(needed) - set(FIELDS):
        raise SystemExit("invalid requested fields")
    methods = [m for m in METHODS if m in out]
    winner = next((m for m in methods if all(not out[m]["misses"][f] for f in needed)), None)
    lines = [
        "|Field|Visible|" + "|".join([*methods, "mcp"]) + "|",
        "|" + "---|" * (3 + len(methods)),
    ]
    for f in FIELDS:
        lines.append(
            f"|{f}|{sum(bool(row[f]) for row in rows)}/12|"
            + "|".join(str(12 - len(out[m]["misses"][f])) for m in [*methods, "mcp"])
            + "|"
        )
    for m, c in out.items():
        lines.append(
            f"\n{m} {c['seconds']:.2f} s/page, shared CPU {c['cpu_cores']:.2f} cores, "
            f"{c['peak_mb']:.0f} MB peak RSS estimate, {c['bytes']} bytes."
        )
    lines.append(f"Winner: {winner or 'visible MCP only'}")
    (d / "grade.md").write_text("\n".join(lines) + "\n")
    if not winner:
        raise SystemExit("visible MCP only, no automated replay")
    group = recipe["extractors"]["embedded" if winner == "embedded" else "http"]
    picks = {
        f: {
            "method": winner,
            "path": group.get(f),
            "evidence": str(d / "grade.json") + " 12/12",
            "cost": {k: v for k, v in out[winner].items() if k != "misses"},
        }
        for f in needed
    }
    recipe["method"] = picks
    r.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n")


def replay(recipe, urls, path, check_drift, pb):
    d = path.parent
    from catalog_skills.site_playbook import _write_out, families_csv, report

    if (d / "drift.md").exists():
        raise SystemExit("drift hold")
    picks = recipe["method"]
    if set(picks) != set(recipe.get("needed", FIELDS)) or any(
        p["method"] not in METHODS for p in picks.values()
    ):
        raise SystemExit("manual click pass required")
    merged = {u: {} for u in urls}
    for m in METHODS:
        if m == "http":
            continue
        fields = [
            f
            for f, p in picks.items()
            if (p["method"] in METHODS[:2] if m == "embedded" else p["method"] == m)
        ]
        if not fields:
            continue
        if not all(workers(picks[f]["cost"], 1) for f in fields):
            raise SystemExit("no worker capacity")
        with session(m, recipe) as (read, _):
            for u, row in merged.items():
                data = read(u, combined=True) if m in METHODS[:2] else {m: read(u)}
                for f in fields:
                    source = data[picks[f]["method"]]
                    row[f] = source[f]
                    row["name"] = data.get("http", source)["name"]
    if check_drift:
        u = random.choice(urls)
        try:
            with session("headed", recipe) as (read, _):
                ref = read(u, reference=True)
        except (Exception, SystemExit) as exc:
            (d / "drift.md").write_text(
                f"Hold chunk {path.stem} {u} browser check failed {type(exc).__name__}\n"
            )
            raise
        bad = [f for f in picks if not equal(merged[u][f], ref[f], f, u)]
        if bad:
            (d / "drift.md").write_text(f"Hold chunk {path.stem} {u} mismatched {bad}\n")
            raise SystemExit("drift")
    results = []
    for u, row in merged.items():
        fields = {}
        for f, v in row.items():
            if f == "specs":
                v = [f"{k}: {x}" for k, x in v]
            if f in ("image", "spec_sheet", "documents") and v:
                v = [urljoin(u, x) for x in (v if isinstance(v, list) else [v])]
            fields[f] = v if isinstance(v, list) else [v] if v else []
        results.append(
            {"url": u, "variant": "article", "fields": fields, "trace": {}, "children_kind": None}
        )
    _write_out({"report": report(pb, results), "results": results}, path, pb)
    families_csv(results, path.with_suffix(".families.csv"))


def digest(path):
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def lock_path(r):
    return r.parents[2] / "method.lock.json"


def seal(d, r, model, out):
    from datetime import date

    recipe = json.loads(r.read_text())
    key = d / "answer-key.jsonl"
    scores = {m: {f: 12 - len(v) for f, v in x["misses"].items()} for m, x in out.items()}
    lock = {
        "date": date.today().isoformat(),
        "model": model,
        "answer_key": str(key),
        "answer_sha256": digest(key),
        "recipe_sha256": digest(r),
        "scores": scores,
        "fields": recipe["method"],
        "stale": False,
    }
    data = json.dumps(lock, indent=2) + "\n"
    (d / "method.lock.json").write_text(data)
    lock_path(r).write_text(data)


def checked(r):
    path = lock_path(r)
    if not path.exists():
        raise SystemExit("missing method lock")
    lock = json.loads(path.read_text())
    recipe = json.loads(r.read_text())
    if (
        not Path(lock["answer_key"]).is_file()
        or lock["stale"]
        or lock["recipe_sha256"] != digest(r)
        or lock["answer_sha256"] != digest(Path(lock["answer_key"]))
        or lock["fields"] != recipe["method"]
        or recipe["domain"] != r.stem
    ):
        raise SystemExit("stale method lock")
    return recipe


def stale(r):
    p = lock_path(r)
    if p.exists():
        lock = json.loads(p.read_text())
        lock["stale"] = True
        p.write_text(json.dumps(lock, indent=2) + "\n")
        Path(lock["answer_key"]).with_name(p.name).write_bytes(p.read_bytes())


def chunk(r, c, o, pb):
    import fcntl

    checked(r)
    folder = Path(json.loads(lock_path(r).read_text())["answer_key"]).parent
    with (folder / ".replay").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        recipe = checked(r)
        version = digest(lock_path(r))
        counter = folder / ("pages-" + version)
        before = int(counter.read_text()) if counter.exists() else 0
        urls = c.read_text().splitlines()
        if not 1 <= len(urls) <= 50:
            raise SystemExit("expected 1-50 pages")
        after = before + len(urls)
        try:
            replay(recipe, urls, o, after >= 500, json.loads(pb.read_text()))
            checked(r)
            if digest(lock_path(r)) != version:
                raise SystemExit("lock changed during replay")
            counter.write_text(str(after % 500))
        except (Exception, SystemExit) as exc:
            if (o.parent / "drift.md").exists() or isinstance(exc, (HTTPError, RuntimeError)):
                stale(r)
            if o.exists():
                o.rename(o.with_suffix(".stopped"))
            raise


if __name__ == "__main__":
    r = Path(sys.argv[2])
    if sys.argv[1] == "check":
        checked(r)
    elif sys.argv[1] == "chunk":
        _, _, _, c, o, _, pb = sys.argv
        chunk(r, Path(c), Path(o), Path(pb))
    else:
        raise SystemExit("use method_pick.py")
