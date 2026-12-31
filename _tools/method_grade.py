"""Grade a twelve-page browser key or replay its approved recipe."""

import hashlib
import json
import os
import random
import re
import resource
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import wait as wait_for_workers
from contextlib import contextmanager
from pathlib import Path
from threading import Event, Lock
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import ProxyHandler, build_opener, proxy_bypass

FIELDS = ["sku", "image", "spec_sheet", "documents", "description", "specs"]
METHODS = ["embedded", "http", "obscura", "webkit", "chromium"]
# Keep sealed recipes readable. New recipes choose a method independently of routing.
REPLAY = [*METHODS, "headless", "http_proxy", "headless_proxy"]


def candidates(recipe):
    yield from METHODS[:2]
    if recipe.get("cache_only"):
        return
    if Path("setup/answers.local.yaml").exists():
        _, count = subprocess.check_output(
            ["bash", "setup/doctor.sh", "--capacity"], text=True
        ).split()
        if int(count):
            yield "http_proxy"
    if __package__:
        from . import browser_mcp
    else:
        import browser_mcp
    if browser_mcp.binary():
        yield "obscura"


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
    if f == "description" and isinstance(a, str) and isinstance(b, str):
        # Browsers and readers can differ on spacing around a printed en dash.
        a, b = (re.sub(r"\s*–\s*", "–", value) for value in (a, b))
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


def own_host(host, recipe, cache_only):
    """The recipe's domain or its subdomains; `also_domains` (a maker's second site) counts for saved pages only."""
    domains = [recipe["domain"], *(recipe.get("also_domains", []) if cache_only else [])]
    return any(host == d or (host or "").endswith("." + d) for d in domains)


def extract(html, specs, calls=None):
    from lxml.html import fromstring

    if specs.get("fractions"):  # 40<sup>3/16</sup> is 40 3/16, and zero-width characters are not printed
        html = re.sub("[\u200b-\u200d\ufeff]|&#(?:8203|8204|8205|65279);", "", re.sub(r"(?<=\d)<sup>(?=\s*\d+/\d)", " <sup>", html))
    root = fromstring(html)
    if specs.get("layout") == "hess_article":
        if __package__:
            from .hess_article import extract as extract_hess
        else:
            from hess_article import extract as extract_hess

        return extract_hess(root)
    for item in root.cssselect(specs["exclude"]) if "exclude" in specs else []:
        item.drop_tree()

    def values(s):
        if "call" in s:
            for url, obj in (calls or {}).items():
                if re.search(s["call"], url):
                    yield from traverse(obj, s["path"].split("."))
            return
        for node in root.xpath(s["xpath"]) if "xpath" in s else root.cssselect(s["css"]):
            if s.get("lines"):  # paragraphs printed on separate lines must not run together
                for b in node.iter("p", "li", "br", "div", "h1", "h2", "h3", "h4", "h5", "h6"):
                    b.text, b.tail = "\n" + (b.text or ""), "\n" + (b.tail or "")
            if s.get("loose"):  # rows are bare text under titles (xpath, relative): one [title, "row | row"] pair per title
                for h in node.xpath(s["loose"]):
                    title = " ".join(h.text_content().split())
                    for c in list(h):
                        h.remove(c)
                    h.text = f"\ue000{title}\ue001"
                for part in node.text_content().split("\ue000")[1:]:
                    k, _, v = part.partition("\ue001")
                    yield [k, " | ".join(" ".join(x.split()) for x in v.splitlines() if x.strip())]
                continue
            if s.get("tabs"):  # node is a tab link: its title, then every printed row of the pane it opens
                for pane in root.xpath("//*[@id=$i]", i=node.get("href", "").lstrip("#")):
                    rows = (s.get("cells", " ").join(" ".join(c.text_content().split()) for c in tr.cssselect("td, th")).strip()
                            for tr in pane.iter("tr"))
                    text = " | ".join(r for r in rows if r)
                    if s.get("list"):  # the pane is a list, not a table: its rows, one per line
                        for b in pane.iter("li", "br", "p", "div"):
                            b.text, b.tail = "\n" + (b.text or ""), "\n" + (b.tail or "")
                        text = "\n".join(" ".join(x.split()) for x in pane.text_content().splitlines() if x.strip())
                    yield [" ".join(node.text_content().split()), text]
                continue
            if s.get("sections"):  # node holds several headings: one [heading, "label: value | value"] pair per heading
                heads, labels, items = (set(node.cssselect(s[k])) for k in ("sections", "label", "value"))
                pair, label = None, ""
                for x in node.iter():
                    text = " ".join(x.text_content().split()) if x in heads | labels | items else ""
                    if x in heads:
                        if pair:
                            yield pair
                        pair, label = [text, ""], ""
                    elif x in labels:
                        label = text + ": "
                    elif x in items and text and pair:
                        pair[1] += (" | " if pair[1] else "") + label + text
                        label = ""
                if pair:
                    yield pair
                continue
            if s.get("zip"):  # node holds lists side by side, or is a table row: the first prints the labels, the next ones the values in the same place
                cols = [[" ".join(x.text_content().split()) for x in c.xpath("./li") or [c]] for c in node.cssselect(s["zip"])]
                if len({len(c) for c in cols}) != 1:
                    raise SystemExit(f"zip: lists of different length {[len(c) for c in cols]}")
                yield from ([k.removesuffix(":").rstrip(), " | ".join(v)] for k, *v in zip(*cols, strict=True) if k)
                continue
            if s.get("columns"):  # node is a table with one header row: one [header, value] pair per filled column
                head, *rows = [[" ".join(c.text_content().split()) for c in tr.cssselect("th, td")] for tr in node.iter("tr")]
                yield from ([k, v] for r in rows for k, v in zip(head, r, strict=True) if k and v)
                continue
            if isinstance(s.get("pair"), str):  # "Material: Cast Iron" in one node: split at the first separator
                k, sep, v = (node if isinstance(node, str) else node.text_content()).partition(s["pair"])
                if sep and k.strip():
                    yield [k.strip(), v.strip()]
                continue
            if "pair" in s:
                pair = [
                    " ".join(x.text_content().strip() for x in node.cssselect(sel))
                    for sel in s["pair"]
                ]
                if s.get("strip_colon"):  # <dt>Brand:</dt><dd>Zieher</dd>: the label without its colon
                    pair[0] = pair[0].removesuffix(":").rstrip()
                if pair[0]:
                    yield pair
                continue
            if s.get("inline_image_alt"):
                for image in node.cssselect(s["inline_image_alt"]):
                    image.tag = "span"
                    image.text = image.get("alt", "")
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
            elif "match" in s:  # a code printed inside a sentence
                if m := re.search(s["match"], v):
                    yield m.group(s.get("match_group", 0))
            else:
                yield v.split(s["split"])[-1] if "split" in s else v

    out = {}
    for f in [*FIELDS, "name"]:
        items = [v for v in values(specs[f]) if v] if f in specs else []
        separator = specs.get(f, {}).get("join")
        if f in ("image", "spec_sheet") and len(items) > 1:
            out[f] = list(dict.fromkeys(items))
        elif f in ("documents", "specs"):
            out[f] = items
        elif separator is not None:
            out[f] = separator.join(items)
        else:
            out[f] = next(iter(items), "")
    return out


def budget():
    if shutil.disk_usage(".").free < 10 * 1024**3:
        raise SystemExit("less than 10 GiB free disk")


def cpu():
    return sum(sum(resource.getrusage(w)[:2]) for w in (0, -1))


def request_gap():
    return max(0.0, float(os.environ.get("DELAY", 0)))


def cached_html(url, *, require_same_url=False):
    cache = Path("runs/_cache/spec-resolve")
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    meta = cache / f"{key}.meta.json"
    body = cache / f"{key}.html"
    if not meta.is_file() or not body.is_file():
        raise SystemExit(f"missing cached HTML: {url}")
    saved = json.loads(meta.read_text())
    media_type = saved.get("type", "").split(";", 1)[0].strip().lower()
    if (
        saved.get("status") != 200
        or media_type not in {"text/html", "application/xhtml+xml"}
        or (require_same_url and saved.get("url") != url)
    ):
        raise SystemExit(f"invalid cached HTML: {url}")
    return body.read_text()


@contextmanager
def session(method, recipe, *, proxy_url=None, wait=None):
    specs = recipe["extractors"]
    cache_only = recipe.get("cache_only", False)
    if cache_only and method not in METHODS[:2]:
        raise SystemExit("cached replay cannot qualify a browser method")
    cache_origin = recipe.get("cache_origin")
    if cache_origin and (
        not cache_only
        or cache_origin != f'http://{recipe["domain"]}'
        or "article_path" not in recipe
        or "article_query" not in recipe
    ):
        raise SystemExit("invalid offline HTTP source scope")
    calls = {}
    from contextlib import ExitStack

    with ExitStack() as stack:
        page = None
        total = [0]
        if cache_only:
            proxy_url = None
        elif proxy_url is None:
            if method.endswith("_proxy"):
                proxy_url = os.getenv("CATALOG_HTTP_PROXY_1") or os.getenv("CATALOG_HTTP_PROXY")
            else:
                proxy_url = ""
        if method.endswith("_proxy") and not proxy_url:
            raise SystemExit("missing approved proxy")
        if not cache_only:
            opener = build_opener(ProxyHandler({"https": proxy_url} if proxy_url else {}))
        if method.startswith("head") or method in METHODS[2:]:
            from playwright.sync_api import sync_playwright

            pw = stack.enter_context(sync_playwright())
            from catalog_skills.playwright_fetch import _playwright_proxy_dict

            proxy = _playwright_proxy_dict(proxy_url)
            if method == "obscura":
                if __package__:
                    from .browser_mcp import serve
                else:
                    from browser_mcp import serve
                endpoint = stack.enter_context(serve(proxy_url))
                browser = pw.chromium.connect_over_cdp(endpoint)
            else:
                engine = pw.webkit if method == "webkit" else pw.chromium
                browser = engine.launch(headless=method != "headed", proxy=proxy)
            stack.callback(browser.close)
            page = browser.new_page(accept_downloads=False)
            if method not in ("headed", "obscura"):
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
            if method in ("webkit", "obscura"):
                def count_bytes(req):
                    size = req.sizes()["responseBodySize"]
                    if total[0] is not None:
                        total[0] = total[0] + size if size >= 0 else None

                page.on("requestfinished", count_bytes)
            else:
                cd = page.context.new_cdp_session(page)
                cd.send("Network.enable")
                cd.on(
                    "Network.loadingFinished",
                    lambda e: total.__setitem__(0, total[0] + e["encodedDataLength"]),
                )
        delay = request_gap()
        last = [0]

        def read(url, combined=False, reference=False):
            budget()
            parts = urlsplit(url)
            origin = f"{parts.scheme}://{parts.netloc}"
            if (
                (parts.scheme != "https" if not cache_origin else origin != cache_origin)
                or not own_host(parts.hostname, recipe, cache_only)
                or parts.username
                or not re.fullmatch(recipe.get("article_path", ".+"), parts.path)
                or (cache_origin and not re.fullmatch(recipe["article_query"], parts.query))
                or (cache_origin and parts.fragment)
            ):
                raise SystemExit("map non-article before replay")
            if cache_only:
                html = cached_html(url, require_same_url=True) if cache_origin else cached_html(url)
            elif wait:
                wait()
            elif delay:
                time.sleep(max(0, delay + last[0] - time.monotonic()))
                last[0] = time.monotonic()
            if page:
                calls.clear()
                from playwright.sync_api import TimeoutError as NavigationTimeout
                try:
                    res = page.goto(url, wait_until="domcontentloaded", timeout=5000)
                except NavigationTimeout:
                    res = page.goto(url, wait_until="domcontentloaded", timeout=20000)
                if res.status >= 400:
                    raise RuntimeError(str(res.status))
                html = page.content()
            elif not cache_only:
                if proxy_url and proxy_bypass(parts.hostname):
                    raise SystemExit("proxy bypass configured for host")
                try:
                    response = opener.open(url, timeout=5)
                except TimeoutError:
                    response = opener.open(url, timeout=20)
                with response as res:
                    raw = res.read()
                    total[0] += len(raw)
                    html = raw.decode()
            if re.search(r"<title>[^<]*(captcha|just a moment|access denied)", html, re.I):
                raise RuntimeError("captcha/block")
            dom = extract(html, specs["reference" if reference else "http"], calls)
            if method == "embedded" and not reference:
                embedded = extract(html, specs["embedded"])
                embedded["name"] = embedded["name"] or dom["name"]
                if not combined:
                    return embedded
                dom["name"] = dom["name"] or embedded["name"]
                if not dom["name"]:
                    raise RuntimeError("missing product")
                return {"embedded": embedded, "http": dom}
            if not dom["name"] and (reference or wait or recipe.get("cache_only")):
                raise RuntimeError("missing product")
            return dom

        yield read, total


def sample_urls(d):
    """The fixed sample: 12 unique products, or every product of a site that publishes fewer (d is .../<host>/<run>)."""
    sample = (d / "sample.txt").read_text().splitlines()
    listed = Path("manufacturers") / d.resolve().parent.name / "02_discover/output/product-urls.txt"
    whole = listed.is_file() and set(sample) == {u.strip() for u in listed.read_text().splitlines() if u.strip()}
    if len(set(sample)) != len(sample) or not (len(sample) == 12 or 0 < len(sample) < 12 and whole):
        raise SystemExit("require 12 unique product pages, or all of them on a smaller site")
    return sample


def grade(d, recipe, collect, *, serial=False):
    sample = sample_urls(d)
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
            "seconds": elapsed / len(sample),
            "cpu_cores": (cpu() - before) / elapsed,
            "peak_mb": sum(resource.getrusage(w).ru_maxrss for w in (0, -1))
            / (1024**2 if sys.platform == "darwin" else 1024),
            "bytes": total[0] if m != "mcp" else None,
        }

    methods = candidates(recipe)
    if serial:
        model, cost = probe("mcp")
    else:
        methods = list(methods)
        with ThreadPoolExecutor(max_workers=1 + len(methods)) as pool:
            jobs = {m: pool.submit(probe, m) for m in ["mcp", *methods]}
        model, cost = jobs["mcp"].result()
    rows = list(map(json.loads, (d / "answer-key.jsonl").read_text().splitlines()))
    if any(row["human"] for row in rows):
        raise SystemExit("human review")
    out = {"mcp": cost | {"misses": {f: [] for f in FIELDS}}}
    for m in methods:
        if serial:
            if not recipe.get("cache_only"):
                time.sleep(request_gap())
            data, cost = probe(m)
        else:
            data, cost = jobs[m].result()
        cost["misses"] = {
            f: [
                i
                for i, (row, got) in enumerate(zip(rows, data, strict=True), 1)
                if not got.get("name", True) or not equal(row[f], got[f], f, row["url"])
            ]
            for f in FIELDS
        }
        out[m] = cost
        required = set(recipe.get("needed", FIELDS)) - {"image"}
        if serial and not any(cost["misses"][f] for f in required):
            break
    (d / "grade.json").write_text(json.dumps(out, indent=2))
    return model, out


def publish(d, r, out):
    rows = list(map(json.loads, (d / "answer-key.jsonl").read_text().splitlines()))
    recipe = json.loads(r.read_text())
    needed = recipe.get("needed", FIELDS)
    if "sku" not in needed or set(needed) - set(FIELDS):
        raise SystemExit("invalid requested fields")
    methods = [m for m in [*METHODS[:2], "http_proxy", *METHODS[2:]] if m in out]
    required = set(needed) - {"image"}
    winner = next((m for m in methods if all(not out[m]["misses"][f] for f in required)), None)
    lines = [
        "|Field|Visible|" + "|".join([*methods, "mcp"]) + "|",
        "|" + "---|" * (3 + len(methods)),
    ]
    for f in FIELDS:
        lines.append(
            f"|{f}|{sum(bool(row[f]) for row in rows)}/{len(rows)}|"
            + "|".join(str(len(rows) - len(out[m]["misses"][f])) for m in [*methods, "mcp"])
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
            "evidence": str(d / "grade.json")
            + f" {len(rows) - len(out[winner]['misses'][f])}/{len(rows)}",
            "cost": {k: v for k, v in out[winner].items() if k != "misses"},
        }
        for f in needed
    }
    recipe["method"] = picks
    r.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n")


def routes(method, size):
    if method not in [*METHODS, "http_proxy"] or not Path("setup/answers.local.yaml").exists():
        return [None] * size
    limit, count = map(int, subprocess.check_output(
        ["bash", "setup/doctor.sh", "--capacity"], text=True).split())
    if method in METHODS[2:] and not limit:
        raise SystemExit("browsing disabled in setup")
    target = int(os.getenv("CATALOG_DOMAIN_LIMIT", str(size)))
    cap = min(size, target, limit if method in METHODS[2:] and limit > 0 else size)
    if cap < 1:
        raise SystemExit("domain on hold")
    paths = [] if method == "http_proxy" else [""]
    if not paths and not count:
        raise SystemExit("proxy replay disabled in setup")
    for i in range(1, min(count, cap - len(paths)) + 1):
        proxy = os.getenv(f"CATALOG_HTTP_PROXY_{i}")
        if i == 1 and not proxy:
            proxy = os.getenv("CATALOG_HTTP_PROXY")
        if not proxy or proxy in paths:
            raise SystemExit(f"missing or duplicate fixed proxy {i}")
        paths.append(proxy)
    return [paths[i % len(paths)] for i in range(cap)]


def capture(method, recipe, merged, fields, picks, paths):
    stop = Event()
    lock = Lock()
    next_load = 0.0
    urls = list(merged)
    pending = iter(urls[len(paths):])
    active = set()
    completed = 0

    def progress():
        with lock:
            print(f"{method} target={len(paths)} active={len(active)} "
                  f"completed={completed}/{len(urls)}", flush=True)

    def wait():
        nonlocal next_load
        if not request_gap():
            return
        with lock:
            if stop.wait(max(0, next_load - time.monotonic())):
                raise SystemExit("host stopped")
            next_load = time.monotonic() + request_gap()

    def run(index):
        nonlocal completed
        done = 0
        start = time.monotonic()
        route = paths.index(paths[index]) + int(method == "http_proxy")
        label = f"proxy-{route}" if route else "direct"
        try:
            options = {} if paths[index] is None else {"proxy_url": paths[index], "wait": wait}
            with session(method, recipe, **options) as (read, _):
                with lock:
                    active.add(index)
                url = urls[index]
                while url is not None:
                    if stop.is_set():
                        return
                    if method in METHODS[:2]:
                        data = read(url, combined=True)
                    else:
                        data = {method: read(url)}
                        if not data[method]["name"]:
                            raise RuntimeError("missing product")
                    for f in fields:
                        source = data[picks[f]["method"]]
                        merged[url][f] = source[f]
                        merged[url]["name"] = data.get("http", source)["name"]
                    done += 1
                    with lock:
                        completed += 1
                        url = next(pending, None)
        except (Exception, SystemExit) as exc:
            stop.set()
            print(f"{label} failed {type(exc).__name__}", flush=True)
            raise
        finally:
            with lock:
                active.discard(index)
            elapsed = time.monotonic() - start
            print(f"{label} {method} completed={done} seconds={elapsed:.2f}", flush=True)

    print(f"{method} target={len(paths)} pages={len(urls)}", flush=True)
    with ThreadPoolExecutor(max_workers=len(paths)) as pool:
        jobs = [pool.submit(run, i) for i in range(len(paths))]
        while wait_for_workers(jobs, timeout=900).not_done:
            progress()
        for job in jobs:
            job.result()
    progress()


def replay(recipe, urls, path, check_drift, pb):
    d = path.parent
    from catalog_skills.site_playbook import _write_out, families_csv, report

    if (d / "drift.md").exists():
        raise SystemExit("drift hold")
    picks = recipe["method"]
    if set(picks) != set(recipe.get("needed", FIELDS)) or any(
        p["method"] not in REPLAY for p in picks.values()
    ):
        raise SystemExit("manual click pass required")
    merged = {u: {} for u in urls}
    for m in REPLAY:
        if m == "http":
            continue
        fields = [
            f
            for f, p in picks.items()
            if (p["method"] in METHODS[:2] if m == "embedded" else p["method"] == m)
        ]
        if not fields:
            continue
        paths = [None] * len(merged) if recipe.get("cache_only") else routes(m, len(merged))
        capture(m, recipe, merged, fields, picks, paths)
    if check_drift:
        u = random.choice(urls)
        try:
            method = "http" if recipe.get("cache_only") else "headed"
            with session(method, recipe) as (read, _):
                ref = read(u, reference=True)
        except (Exception, SystemExit) as exc:
            (d / "drift.md").write_text(
                f"Hold chunk {path.stem} {u} reference check failed {type(exc).__name__}\n"
            )
            raise
        bad = [f for f in picks if f != "image" and not equal(merged[u][f], ref[f], f, u)]
        if bad:
            (d / "drift.md").write_text(f"Hold chunk {path.stem} {u} mismatched {bad}\n")
            raise SystemExit("drift")
    cached_results = {}
    if recipe.get("cache_only"):
        import asyncio

        from catalog_skills.site_playbook import check_html_only

        checked_pages = asyncio.run(check_html_only(pb, urls, Path("runs/_cache/spec-resolve"), 0,
                                                    cache_only=True))
        if checked_pages["report"]["unmatched_pages"] or len(checked_pages["results"]) != len(urls):
            raise SystemExit("cached playbook did not match every product")
        cached_results = {page["url"]: page for page in checked_pages["results"]}

    results = []
    for u, row in merged.items():
        result = cached_results.get(u) or {"url": u, "variant": "article", "fields": {},
                                           "trace": {}, "children_kind": None}
        fields = result["fields"]
        for f, v in row.items():
            if f == "specs":
                v = [f"{k}: {x}" for k, x in v]
            if f in ("image", "spec_sheet", "documents") and v:
                v = [urljoin(u, x) for x in (v if isinstance(v, list) else [v])]
            values = v if isinstance(v, list) else [v] if v else []
            if f in ("image", "spec_sheet") and u in cached_results:
                values = list(dict.fromkeys(values + fields.get(f, [])))
            if f == "sku" and recipe.get("sku_kind") == "series":
                f = "series"
            fields[f] = values
        if recipe.get("sku_kind") == "series" and not fields.get("sku"):
            fields["sku"] = []
            result.setdefault("missing_fields", {})["sku"] = "series only"
        for key in row:
            if key in fields and not fields[key]:
                missing = result.setdefault("missing_fields", {})
                missing.setdefault(key, "no value returned by extractor")
        results.append(result)
    _write_out({"report": report(pb, results), "results": results}, path, pb)
    families_csv(results, path.with_suffix(".families.csv"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lock_path(r):
    return r.parents[2] / "method.lock.json"


def seal(d, r, model, out):
    from datetime import date

    recipe = json.loads(r.read_text())
    key = d / "answer-key.jsonl"
    n = len(key.read_text().splitlines())
    scores = {m: {f: n - len(v) for f, v in x["misses"].items()} for m, x in out.items()}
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

    if o.parent.parent.name == "06_run":
        if __package__:
            from . import product_fields
        else:
            import product_fields
        worth = o.parents[2] / "00_worth"
        if error := product_fields.check_stage(worth):
            raise SystemExit(error)
    checked(r)
    folder = Path(json.loads(lock_path(r).read_text())["answer_key"]).parent
    with (folder / ".replay").open("a") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        recipe = checked(r)
        version = digest(lock_path(r))
        counter = folder / ("pages-" + version)
        before = int(counter.read_text()) if counter.exists() else 0
        urls = c.read_text().splitlines()
        if not urls:
            raise SystemExit("expected at least one page")
        after = before + len(urls)
        # Reserve drift checks by submitted pages. Never hold a host lock during I/O.
        counter.write_text(str(after % 500))
        fcntl.flock(guard, fcntl.LOCK_UN)
        try:
            replay(recipe, urls, o, after >= 500, json.loads(pb.read_text()))
            if o.parent.parent.name == "06_run":
                rows = json.loads(o.read_text())["results"]
                if any(row.get("variant") for row in rows) and (error := product_fields.check_rows(rows, published=product_fields.discovered(worth.parent))):
                    raise SystemExit(error)
            checked(r)
            if digest(lock_path(r)) != version:
                raise SystemExit("lock changed during replay")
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
