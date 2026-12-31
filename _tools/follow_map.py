#!/usr/bin/env python3
"""Make the scrape follow the map discovery wrote (rule 2.8). gate.py runs `check`, so no stage can skip it.

    python _tools/follow_map.py plan  <slug>    every field with its routes, in the order they must be tried
    python _tools/follow_map.py pages <slug>    log what 06_run read on the product pages (no model, no request)
    python _tools/follow_map.py docs  <slug> [--cache-only]    read the document fields with the model tested for this site
    python _tools/follow_map.py log   <slug> <product-url> <field> <rank> <result> [value] [evidence]
    python _tools/follow_map.py check <slug>    exit 0 only if the map was followed; writes coverage.csv
    python _tools/follow_map.py selftest

Order for every product and field: rank 1 of source-map.csv, then rank 2, and so on. Only when EVERY mapped route was tried
and failed may an agent invent a new one: add it to source-map.csv as the last rank, `how` starting "new route:", use it on
every product still missing the field, and log it here. Results: found, not_printed, no_document, dead, error, refused,
not_opened (we chose not to open it: outside the approval or held; needs the reason as value, counted on its own).
`refused` (login, robot check, 401, 403, 406, 429) ends the search: a new route is never a way around a refusal.
"""

import csv
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = ["product", "field", "rank", "source", "result", "value", "evidence"]
FAILED = {"not_printed", "no_document", "dead", "error"}
CLOSED = {"refused", "not_opened"}  # both end the search
RESULTS = FAILED | CLOSED | {"found"}
KINDS = {  # words in a map source or a document type -> kind of document
    "sheet": r"spec|sheet|submittal|cut ?sheet|datasheet|fact", "manual": r"manual|install|instruction",
    "brochure": r"brochure|leaflet|flyer|catalog|catalogue|literature|line card", "certificate": r"certif|declaration",
    "drawing": r"drawing|dimension", "photometry": r"photometr"}
CAP = 60_000  # characters of document text per product in one question


def out(ws, stage):
    return ws / stage / "output"


def table(path):
    if not path.is_file():
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def routes(ws):
    """{field: [route, ...]} best first. A source of `none` or `not published` is discovery saying there is no route."""
    m = defaultdict(list)
    for r in table(out(ws, "00_worth") / "source-map.csv"):
        source = (r.get("source") or "").strip()
        if r.get("field") and source and not re.match(r"(none|not published|n/?a)\b", source, re.I):
            m[r["field"].strip()].append({**r, "source": source, "rank": int(float(r.get("rank") or 1))})
    return {f: sorted(v, key=lambda r: r["rank"]) for f, v in m.items()}


def kind(route):
    """page, document or hand (an image, a configurator, an index page: an agent reads it and uses `log`)."""
    s = route["source"].lower()
    if re.search(r"image|picture|view|ocr", s):
        return "hand"
    if re.search(r"\bpage|json|html", s) and not re.search(r"index|listing|categor|download", s):
        return "page"
    return "document" if groups(s) else "hand"


def groups(text):
    return {g for g, rx in KINDS.items() if re.search(rx, str(text), re.I)}


def replays(ws):
    rows = []
    for p in sorted(out(ws, "06_run").glob("c[0-9a-z][0-9a-z][0-9a-z]*.json")):
        rows += json.loads(p.read_text(encoding="utf-8")).get("results", [])
    return rows


def products(ws):
    """Product pages 06 matched. Before 06 ran: the discovered list."""
    seen = [r["url"] for r in replays(ws) if r.get("variant")]
    if not seen:
        f = out(ws, "02_discover") / "product-urls.txt"
        seen = [x.strip() for x in f.read_text().splitlines() if x.strip()] if f.is_file() else []
    return list(dict.fromkeys(seen))


def is_alive(info):
    """206 is the answer to a link check that asked for the first bytes only: the file exists."""
    return str(info.get("status", "200")) in ("200", "206", "None", "")


def documents(ws):
    """[(url, info, product pages)] from discovery's documents.json plus the links 06 found on each page."""
    f = out(ws, "00_worth") / "documents.json"
    data = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    for key in ("documents", "files", "docs"):
        if isinstance(data, dict) and isinstance(data.get(key), (dict, list)):
            data = data[key]
    items = data.items() if isinstance(data, dict) else [(x.get("url"), x) for x in data if isinstance(x, dict)]
    docs = {}
    for url, x in items:
        if str(url).startswith("http") and isinstance(x, dict):
            linked = [p for k in ("pages", "products", "product_urls") if isinstance(x.get(k), list) for p in x[k]]
            docs[url] = (dict(x), {p for p in linked if isinstance(p, str)})
    for r in replays(ws):
        for field, values in (r.get("fields") or {}).items():
            for v in values or []:
                if isinstance(v, str) and v.startswith("http") and ".pdf" in v.lower():
                    x, pages = docs.setdefault(v, ({"type": field, "from_06": True}, set()))
                    if x.get("from_06") and field not in x["type"].split():
                        x["type"] += " " + field  # listed under two fields (documents and data_sheet_url): it is both
                    pages.add(r["url"])
    return [(u, x, pages) for u, (x, pages) in docs.items()]


def identity(ws):
    """{page: "name: X; sku: Y"} so the reader can tell which row of a sheet with several models is this product."""
    who = {}
    for r in replays(ws):
        got = {k: " | ".join(map(str, v if isinstance(v, list) else [v]))[:200] for k, v in (r.get("fields") or {}).items()
               if v and re.fullmatch(r"name|title|sku|(base_)?model(_(number|code|order_code))?|order_code|part_number|item_number|catalog_number", k)}
        who.setdefault(r.get("url"), "; ".join(f"{k}: {v}" for k, v in got.items()))
    return who


def ledger(ws):
    return out(ws, "07_links") / "route-log.csv"


def save(ws, new):
    """Latest answer per product, field and rank wins."""
    rows = {(r["product"], r["field"], str(r["rank"])): r for r in [*table(ledger(ws)), *new]}
    path = ledger(ws)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows(rows.values())
    tmp.replace(path)


def row(product, route, result, value="", evidence=""):
    return {"product": product, "field": route["field"], "rank": route["rank"], "source": route["source"],
            "result": result, "value": value, "evidence": evidence}


def pages(ws):
    """A mapped page field the playbook has no step for is NOT logged, so `check` reports it as never tried."""
    new, no_step = [], set()
    for r in replays(ws):
        if not r.get("variant"):
            continue
        got = r.get("fields") or {}
        for field, rs in routes(ws).items():
            name = next((n for n in (field, field.removesuffix("_url")) if n in got), None)
            for route in (x for x in rs if kind(x) == "page"):
                if name is None:
                    no_step.add(field)
                    continue
                v = " | ".join(map(str, got[name] or []))
                new.append(row(r["url"], route, "found" if v else "not_printed", v, r["url"]))
    save(ws, new)
    print(f"{len(new)} page answers logged")
    if no_step:
        print("no playbook step for mapped page fields, add them in 04 and rerun 06:", ", ".join(sorted(no_step)))
    return 0


def sheet_text(ws, url, info):
    """Saved text of a document, or None when nobody has read it yet."""
    base = out(ws, "00_worth")
    index = base / "sheet-text.json"
    saved = json.loads(index.read_text(encoding="utf-8")) if index.is_file() else {}
    name = (saved.get(url) or {}).get("text") or info.get("text")
    for root in (base, out(ws, "07_links")):
        if isinstance(name, str) and name.endswith(".txt") and (root / name).is_file():
            return (root / name).read_text(encoding="utf-8", errors="replace")
    import hashlib
    f = out(ws, "07_links") / "spec-text" / (hashlib.sha256(url.encode()).hexdigest()[:12] + ".txt")
    return f.read_text(encoding="utf-8") if f.is_file() else None


def fetch_texts(ws, wanted, delay):
    """Read each unread PDF once: stream, keep the text, delete the file. Returns {url: result} for those not read."""
    import hashlib
    import shutil
    import subprocess
    import tempfile
    import time
    try:
        import pypdfium2
    except ImportError:
        pypdfium2 = None
    if not shutil.which("pdftotext") and not pypdfium2:
        print(f"{len(wanted)} documents not read: no PDF reader here. Run `uv pip install pypdfium2` or install Poppler, then rerun")
        return {}

    def read(pdf):
        if shutil.which("pdftotext"):
            return "\n".join(pdf_pages(pdf))
        with pypdfium2.PdfDocument(pdf) as doc:
            return "\n".join(page.get_textpage().get_text_range() for page in doc)

    sys.path.insert(0, str(ROOT / "src"))
    os.environ.pop("MISTRAL_API_KEY", None)  # paid OCR needs its own yes (rule 4)
    import httpx
    from catalog_skills.spec_resolve import _DEFAULT_HEADERS, pdf_pages
    from concurrent.futures import ThreadPoolExecutor
    from threading import Lock
    from catalog_skills.rate_limit import retry_after

    failed = {}
    pdfium = Lock()  # PDFium requires exclusive access within the process.
    deadlines = {}
    pacing = Lock()
    with httpx.Client(headers=_DEFAULT_HEADERS, timeout=10, follow_redirects=True,
                      limits=httpx.Limits(max_connections=None)) as client:
        def fetch(url):
            host = httpx.URL(url).host
            while True:
                with pacing:
                    remaining = deadlines.get(host, 0) - time.monotonic()
                    if remaining <= 0:
                        deadlines[host] = time.monotonic() + delay
                        break
                time.sleep(remaining)
            with tempfile.TemporaryDirectory() as tmp:
                pdf, size = Path(tmp) / "d.pdf", 0
                try:
                    with client.stream("GET", url) as r:
                        if r.status_code in (401, 403, 406, 429) or "cf-mitigated" in r.headers:
                            if r.status_code == 429:
                                with pacing:
                                    until = time.monotonic() + retry_after(r.headers.get("retry-after"))
                                    deadlines[host] = max(deadlines[host], until)
                            failed[url] = "refused"
                            print(f"STOP {host}: {r.status_code}")
                            return
                        if r.status_code != 200:
                            failed[url] = "dead"
                            return
                        with open(pdf, "wb") as f:
                            for part in r.iter_bytes():
                                size += len(part)
                                if size > 40 * 1024 * 1024:
                                    break
                                f.write(part)
                    if size > 40 * 1024 * 1024 or pdf.read_bytes()[:5] != b"%PDF-":
                        failed[url] = "error"
                        return
                    if shutil.which("pdftotext"):
                        text = read(pdf)
                    else:
                        with pdfium:
                            text = read(pdf)
                except (httpx.HTTPError, OSError, RuntimeError, subprocess.TimeoutExpired):
                    failed[url] = "error"
                    return
            if len(text.split()) < 20:  # a scan: an agent looks at it and logs the answer, never "not printed"
                print(f"no text layer, read by eye: {url}")
                return
            f = out(ws, "07_links") / "spec-text" / (hashlib.sha256(url.encode()).hexdigest()[:12] + ".txt")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")

        pending = dict.fromkeys(wanted)
        if pending:
            with ThreadPoolExecutor(len(pending)) as pool:
                list(pool.map(fetch, pending))
    return failed


def settings(ws, fields):
    """{(model, effort): [fields]}. The tested setting reads, except fields it read badly in the test (rule 4.6 item 5)."""
    base = out(ws, "00_worth")
    summary = json.loads((base / "summary.json").read_text())
    model, effort = summary.get("scrape_model"), summary.get("scrape_effort")
    if not model or not effort:
        sys.exit("STOP: no tested model for this site. Run discovery step F6 first (rule 4.6).")
    bench = json.loads((base / "model-bench.json").read_text()) if (base / "model-bench.json").is_file() else {}
    rows = sorted(bench.get("results", []), key=lambda r: r["usd_per_1000_products"])
    if os.environ.get("CATALOG_MODEL_AGENT") == "claude":
        rows = [r for r in rows if r["model"].startswith("claude-")]
        if not model.startswith("claude-"):
            sys.exit("STOP: select a verified Claude setting for this site before document reads")
    mine = next((r for r in rows if r["model"] == f"{model}@{effort}"), {})
    disputes = ROOT / "runs" / ws.name / "bench" / "disputes.json"
    code_wrong = any(re.search("code|sku|model", d.get("field", "")) for d in json.loads(disputes.read_text())) if disputes.is_file() else False
    split = defaultdict(list)
    for f in fields:
        pickd = (model, effort)
        if f in mine.get("weak_fields", {}) or (code_wrong and f in ("order_code", "sku", "catalog_number")):
            better = next((r["model"] for r in rows if f not in r.get("weak_fields", {}) and r["agreement"] == 1.0), None)
            pickd = tuple(better.split("@")) if better else pickd
        split[pickd].append(f)
    return split


def dropped(answered, kept):
    """Values the model returned that no sheet prints as one string (often a value wrapped over two lines)."""
    return list(dict.fromkeys(str(v) for v in answered if v not in kept and str(v).strip()))


def docs(ws, delay=0.0, *, cache_only=False):
    """One round per rank: rank 2 is read only for products where rank 1 did not have the field."""
    for rank in sorted({r["rank"] for rs in routes(ws).values() for r in rs if kind(r) == "document"}):
        read_rank(ws, rank, delay, cache_only=cache_only)
    return 0


def read_rank(ws, rank, delay, *, cache_only=False):
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    sys.path.insert(0, str(ROOT / "_tools"))
    import model_bench as bench
    plan = {f: [r for r in rs if kind(r) == "document" and r["rank"] == rank] for f, rs in routes(ws).items()}
    plan = {f: rs for f, rs in plan.items() if rs}
    logged = table(ledger(ws))
    done = {(r["product"], r["field"]) for r in logged if r["result"] == "found" and int(r["rank"]) <= rank
            or r["result"] in ("not_printed", *CLOSED) and int(r["rank"]) == rank}
    wanted_kinds = set().union(*(groups(r["source"]) for rs in plan.values() for r in rs)) if plan else set()
    all_docs = [(u, x, p) for u, x, p in documents(ws) if groups(x.get("type")) & wanted_kinds]
    alive = [d for d in all_docs if is_alive(d[1])]
    needed = {}
    for product in products(ws):
        for f, rs in plan.items():
            if (product, f) not in done:
                needed.setdefault(product, set()).update(*(groups(r["source"]) for r in rs))
    unread = [u for u, x, p in alive if any(groups(x.get("type")) & needed.get(i, set()) for i in p) and sheet_text(ws, u, x) is None]
    if cache_only and unread:
        print(f"{len(unread)} unread documents at rank {rank}; only saved text will be read")
    failed = fetch_texts(ws, unread, delay) if unread and not cache_only else {}
    texts = {u: t for u, x, _ in alive if (t := sheet_text(ws, u, x)) is not None}
    new, src, order, cut = [], {}, {}, set()
    who = identity(ws)
    for product in products(ws):
        mine = sorted((d for d in all_docs if product in d[2]), key=lambda d: len(d[2]))  # its own sheets before shared ones
        for field, rs in plan.items():
            for route in rs:
                fit = [u for u, x, _ in mine if groups(x.get("type")) & groups(route["source"])]
                if (product, field) in done:
                    continue
                if not fit:
                    new.append(row(product, route, "no_document"))
                elif not any(u in texts for u in fit):
                    why = {failed.get(u, "dead" if u not in {a[0] for a in alive} else "") for u in fit}
                    result = next((w for w in ("refused", "error", "dead") if w in why), "")
                    if result and "" not in why:
                        new.append(row(product, route, result, "", fit[0]))
                    # nobody read it: not logged, so `check` stops the stage
                else:
                    whole = all(u in texts or u in failed or u not in {a[0] for a in alive} for u in fit)
                    order.setdefault(product, {})[(field, route["rank"])] = (route, [u for u in fit if u in texts], whole)
        used = list(dict.fromkeys(u for _, us, _ in order.get(product, {}).values() for u in us))
        if used:
            body = f"Product page: {product}\n{who.get(product, '')}\nA document can cover several models: read only this product's own row, column or section.\n" + "".join(f"\n--- document {u}\n{texts[u]}" for u in used)
            if len(body) > CAP:  # ponytail: a long catalogue is mostly other products, so it is not split: what the cut hides is logged error, read it by hand
                cut.add(product)
                print(f"text cut at {CAP} characters: {product}")
            src[product] = body[:CAP]
    save(ws, new)
    hints = {f: f"{f.replace('_', ' ')} of this product, not of an accessory, driver or control sold for it (if this product is itself one, read its own values). Copy it as printed. Where: "
                + "; ".join(f"{r['source']}: {r.get('where') or ''}" for r in rs)
                + (f". Known traps: {t}" if (t := "; ".join(r["traps"] for r in rs if r.get("traps"))) else "")
             for f, rs in plan.items()}
    jobs = []
    for (model, effort), fields in settings(ws, plan).items():
        ids = [p for p in src if any(f in fields for f, _ in order[p])]
        if ids:
            jobs.extend((model, effort, fields, [p]) for p in ids)

    def one(job):
        model, effort, fields, ids = job
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "schema.json").write_text(json.dumps(bench.SCHEMA))
            (d / "short.md").write_text(bench.SHORT + "\n")
            short = {f"p{n}": p for n, p in enumerate(ids, 1)}  # small models drop products with a web address as id
            got, use, why = bench.ask(d, {f: hints[f] for f in fields}, {k: src[p] for k, p in short.items()}, model, effort, list(short))
        if not use:
            print(f"FAILED {model}@{effort} {len(ids)} products: {why}", flush=True)
            return
        answers = {short.get(p.get("id")): {x["field"]: x["values"] for x in p.get("fields", [])} for p in got}
        rows, partial = [], []
        for p in ids:
            if p not in answers:
                continue  # the model skipped it: stays untried, a rerun asks again
            for (field, _), (route, urls, whole) in order[p].items():
                if field not in fields:
                    continue
                hits = [(v, u) for v in answers[p].get(field, []) for u in urls if bench.printed(v, bench.norm(texts[u]))]
                if not hits and not whole:
                    continue  # another of its documents is still unread: not proven missing
                first = {re.sub(r"\s+", " ", v): u for v, u in reversed(hits)}
                loose = dropped(answers[p].get(field, []), {v for v, _ in hits})  # answered, but not printed that way
                partial += [{"product": p, "field": field, "value": v, "sheets": " | ".join(urls)} for v in loose if hits]
                lost = not hits and not loose and p in cut  # the model never saw the end of the text: that is not "not printed"
                rows.append(row(p, route, "found" if hits else "error" if lost else "not_printed",
                                " | ".join(first) if hits else f"text cut at {CAP} characters" if lost
                                else ("UNCONFIRMED " + " | ".join(loose) if loose else ""),
                                " | ".join(dict.fromkeys(first.values())) or urls[0]))
        with lock:
            save(ws, rows)
            if partial:
                side = ledger(ws).parent / "dropped-values.csv"
                new_file = not side.is_file()
                with open(side, "a", encoding="utf-8", newline="") as f:
                    w = csv.DictWriter(f, list(partial[0]))
                    if new_file:
                        w.writeheader()
                    w.writerows(partial)
                print(f"DROPPED {len(partial)} values from fields logged found: check them in {side.name}", flush=True)
        if lost := [p for p in ids if p not in answers]:
            print("no answer, rerun docs:", ", ".join(lost), flush=True)
        print(f"ok {model}@{effort} {len(ids)} products in={use['input_tokens']} out={use['output_tokens']}", flush=True)

    from threading import Lock
    lock = Lock()
    if not jobs:
        return
    with ThreadPoolExecutor(len(jobs)) as pool:
        list(pool.map(one, jobs))


def log(ws, product, field, rank, result, value="", evidence=""):
    route = next((r for r in routes(ws).get(field, []) if str(r["rank"]) == rank), None)
    if not route:
        sys.exit(f"{field} rank {rank} is not in source-map.csv. Add the route there first (rule 2.8).")
    if result not in RESULTS or (result == "found" and not (value and evidence)):
        sys.exit(f"result must be one of {sorted(RESULTS)}; found needs a value and an evidence URL")
    if result == "not_opened" and not value.strip():
        sys.exit("not_opened needs the reason and who decided it as value")
    if product not in products(ws):
        sys.exit("not a product of this run")
    save(ws, [row(product, route, result, value, evidence)])
    return 0


def problems(ws, write=True):
    """Why this run did not follow the map. Empty = it did."""
    plan, items = routes(ws), products(ws)
    if not plan:
        return []
    if not items:
        return ["no product list"]
    log_rows = defaultdict(dict)
    for r in table(ledger(ws)):
        log_rows[r["product"], r["field"]][int(r["rank"])] = r
    bad, cover = [], []
    for field, rs in plan.items():
        found = missing = skipped = invented = refused = unopened = 0
        for product in items:
            tried = log_rows.get((product, field), {})
            hit = next((r["rank"] for r in rs if tried.get(r["rank"], {}).get("result") == "found"), None)
            before = [r for r in rs if hit is None or r["rank"] < hit]
            ends = {tried.get(r["rank"], {}).get("result") for r in before} & CLOSED
            stop = bool(ends)
            found, refused = found + (hit is not None), refused + ("refused" in ends and hit is None)
            unopened += ends == {"not_opened"} and hit is None
            if stop and hit is not None and new_route(next(r for r in rs if r["rank"] == hit)):
                invented += 1
            elif not (stop and hit is None) and any(tried.get(r["rank"], {}).get("result") not in FAILED | {"not_opened"} for r in before):
                skipped += 1
            elif hit is None:
                missing += 1
        cover.append({"field": field, "found": found, "products": len(items), "tried_everything_not_found": missing,
                      "refused": refused, "not_opened": unopened, "route_skipped": skipped, "discovery_saw": rs[0].get("coverage", "")})
        if skipped:
            bad.append(f"{field}: a mapped route was skipped on {skipped} of {len(items)} products")
        if invented:
            bad.append(f"{field}: a new route was used around a refusal on {invented} products")
        if not found and not refused and not unopened and not skipped and not re.match(r"0\b", rs[0].get("coverage") or ""):
            bad.append(f"{field}: 0 found, discovery saw {rs[0].get('coverage')}: the route is read wrongly, fix it")
    if write and ledger(ws).parent.is_dir():
        with open(ledger(ws).parent / "coverage.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(cover[0]))
            w.writeheader()
            w.writerows(cover)
    return bad


def new_route(route):
    return (route.get("how") or "").lower().startswith("new route")


def show(ws):
    for field, rs in routes(ws).items():
        print(field)
        for r in rs:
            print(f"  {r['rank']}. [{'LAST RESORT' if new_route(r) else kind(r)}] {r['source']}: {r.get('where') or ''}"
                  + (f"  (trap: {r['traps']})" if r.get("traps") else ""))
    print("\nTry them in this order. Invent a route only for a product and field where every line above failed.")
    return 0


def check(ws):
    bad = problems(ws)
    if n := len(table(ledger(ws).parent / "dropped-values.csv")):
        print(f"WARNING {n} dropped values in dropped-values.csv: add the ones the sheet prints, say in REPORT.md what is left")
    if n := sum((r["value"] or "").startswith("UNCONFIRMED") for r in table(ledger(ws))):
        print(f"WARNING {n} rows logged not_printed hold UNCONFIRMED values in route-log.csv: check them against the sheet")
    if n := sum((r["value"] or "").startswith("text cut at") for r in table(ledger(ws))):
        print(f"WARNING {n} values not looked for past the cut of a long document: read those pages by hand, then `log`")
    print("\n".join(f"STOP {b}" for b in bad) or "map followed")
    return 1 if bad else 0


def selftest():
    import tempfile
    assert dropped(["8 = 480v", "120v-277v", "120v-277v", ""], {"8 = 480v"}) == ["120v-277v"] and dropped(["a"], {"a"}) == []
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "a.com"
        for s in ("00_worth", "02_discover", "06_run", "07_links"):
            out(ws, s).mkdir(parents=True)
        head = "field,rank,source,where,how,coverage,traps,evidence_url\n"
        smap = out(ws, "00_worth") / "source-map.csv"
        smap.write_text(head + "name,1,product page,h1,HTTP,2/2,,u\norder_code,1,spec sheet text,How to specify,text,2/2,,u\n"
                        "order_code,2,product page,table,HTTP,1/2,,u\netim,9,none,,,0,,\n")
        out(ws, "06_run").joinpath("caaa.json").write_text(json.dumps({"results": [
            {"url": "https://a.com/1", "variant": "v", "fields": {"name": ["One"], "order_code": []}},
            {"url": "https://a.com/2", "variant": "v", "fields": {"name": ["Two"], "order_code": ["Z-2"]}}]}))
        assert "etim" not in routes(ws) and problems(ws)
        pages(ws)
        assert problems(ws) == ["order_code: a mapped route was skipped on 2 of 2 products"]  # the PDF route was not tried
        log(ws, "https://a.com/1", "order_code", "1", "found", "A-1", "https://a.com/1.pdf")
        log(ws, "https://a.com/2", "order_code", "1", "not_printed")
        assert problems(ws) == []
        log(ws, "https://a.com/1", "order_code", "1", "not_printed")
        assert problems(ws) == []  # every mapped route tried and logged: a gap with a reason
        smap.write_text(smap.read_text() + "order_code,3,warranty page,footer,new route: seen on 1,,,u\n")
        assert problems(ws)  # the new route must be tried on every product still missing the field
        log(ws, "https://a.com/1", "order_code", "3", "found", "A-1", "https://a.com/w")
        assert problems(ws) == []
        log(ws, "https://a.com/1", "order_code", "1", "refused")
        assert "around a refusal" in problems(ws)[0]
        log(ws, "https://a.com/1", "order_code", "1", "not_opened", "outside the approval")
        assert "around a refusal" in problems(ws)[0]  # no way around it either
        smap.write_text(smap.read_text().replace("order_code,3,warranty page,footer,new route: seen on 1,,,u\n", ""))
        assert problems(ws) == [] and table(ledger(ws).parent / "coverage.csv")[1]["not_opened"] == "1"
        log(ws, "https://a.com/1", "order_code", "2", "found", "A-1", "https://a.com/1")
        assert problems(ws) == []  # the next mapped route may still find it
        for bad in (("order_code", "7", "found"), ("order_code", "1", "found"), ("order_code", "1", "not_opened")):
            try:
                log(ws, "https://a.com/1", *bad)
            except SystemExit:
                continue
            raise AssertionError(bad)
    print("selftest ok")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["selftest"]:
        sys.exit(selftest())
    if len(a) < 2 or not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", a[1]):
        sys.exit(__doc__)
    home = ROOT / "manufacturers" / a[1]
    if a[0] == "log" and 6 <= len(a) <= 8:
        sys.exit(log(home, *a[2:]))
    if a[0] == "docs" and a[2:] == ["--cache-only"]:
        sys.exit(docs(home, cache_only=True))
    if len(a) != 2 or a[0] not in ("plan", "pages", "docs", "check"):
        sys.exit(__doc__)
    sys.exit({"plan": show, "pages": pages, "docs": docs, "check": check}[a[0]](home))
