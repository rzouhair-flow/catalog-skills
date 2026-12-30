import asyncio
import re
import shutil
import threading
import time
import traceback
from urllib.parse import urlsplit

from _tools import gate
from _tools import product_fields as pf
from bs4 import BeautifulSoup

from catalog_skills.catalog_ops import extract_compact_page_evidence
from catalog_skills.verify import page_documents

from . import routes
from .evidence import enrich, pdf_fields
from .inventory import Client, Hold, TemporaryOutage, out, save, tick
from .repair import pdf, read, reconcile, selected, terms

browsers = threading.Lock()
version = 4


def inputs(o):
    return {
        p.name: p.stat().st_mtime_ns
        for p in [
            o / n
            for n in (
                "robots.txt",
                "inventory.json",
                "discovery-checklist.md",
                "field-report.md",
                "gaps.json",
                "products.txt",
                "sample.txt",
                "pages.json",
                "sheets.json",
                "routes.json",
                "capacity.json",
                "model-bench.md",
            )
        ]
        if p.is_file()
    }


transient = {
    "ConnectError",
    "ReadTimeout",
    "TemporaryOutage",
    "ConnectTimeout",
    "ReadError",
    "gaierror",
    "TimeoutError",
    "KeyError",
}


def extract(u, html):
    a = extract_compact_page_evidence(u, html)
    s = BeautifulSoup(html, "lxml")
    v = {
        "name": a.get("product_name"),
        "description": a.get("description"),
        "image": a.get("image_url"),
    }
    v.update(enrich(u, html, a))
    return {
        "title": s.title.get_text(strip=True)[:400] if s.title else "",
        "fields": v,
        "complete": all(v.get(k) for k in pf.REQUIRED),
        "expanded": True,
        "documents": page_documents(html, u),
        "gallery": [i for i in a.get("image_urls", []) if "placeholder" not in i.lower()],
        "structured": routes.structured(html),
    }


def checkpoint(o):
    p = o / "before-repair"
    if p.exists():
        return
    tmp = o / "baseline.tmp"
    tmp.mkdir(exist_ok=True)
    for f in o.iterdir():
        if f.is_file() and f.suffix in (".json", ".md", ".csv", ".txt", ".log"):
            shutil.copy2(f, tmp / f.name)
    tmp.rename(p)


def held(o):
    old = read(o / "discovery-state.json")
    reason = old.get("reason", "") + " " + read(o / "inventory.json").get("reason", "")
    if (o / "access-hold.json").exists() or re.search(
        "denied|challenge|rate or|rate limit|access hold|nonpublic", reason, re.I
    ):
        return True
    return routes.held(o, read(o / "routes.json"))


def retry(o, phase, msg):
    state = read(o / "retry.json")
    count = state.get("count", 0) + 1 if state.get("phase") == phase else 1
    until = time.time() + 300 * count if count <= 2 else None
    save(o / "retry.json", {"phase": phase, "count": count, "reason": msg, "next_utc": until})
    return "retry scheduled" if until else "evidence review"


def apply(o, rows, docs, reason, stage):
    state = reconcile(o, rows, docs, reason, stage)
    state.update(
        version=version,
        inputs=inputs(o),
        next_utc=read(o / "retry.json").get("next_utc") if stage == "retry scheduled" else None,
    )
    save(o / "discovery-state.json", state)
    return state


def offline(r):
    o = out(r["domain"])
    checkpoint(o)
    old = read(o / "discovery-state.json")
    inv = read(o / "inventory.json")
    if (
        old.get("version") == version
        and old.get("inputs") == inputs(o)
        and held(o) == (old.get("stage") == "access hold")
    ):
        return
    reason = old.get("reason") or inv.get("reason") or "inventory pending"
    rows = read(o / "pages.json")
    docs = read(o / "sheets.json")
    for v in docs.values():
        if v.get("text"):
            v["fields"] = pdf_fields(v["text"])
    if docs:
        save(o / "sheets.json", docs)
    stage = "access hold" if held(o) else "repair queued"
    log = o / "requests.log"
    if stage != "access hold" and log.exists():
        recent = log.read_text().splitlines()[-10:]
        down = [
            float(line.split()[0])
            for line in recent
            if len(line.split()) > 2 and line.split()[1] in ("500", "502", "503", "504")
        ]
        if down and time.time() - max(down) < 300:
            reason = "TemporaryOutage"
            stage = retry(o, "sample", reason)
    if stage == "access hold" and not (o / "access-hold.json").exists():
        save(o / "access-hold.json", {"reason": reason, "time": time.time()})
    apply(o, rows, docs, reason, stage)


def scan(a, sel, rows):
    o = a.o
    temp = []
    for u in sel:
        v = rows.get(u, {})
        if v.get("expanded") or (v.get("error") and v["error"] not in transient):
            continue
        try:
            x = a.fetch(u)
            if not x or b"<" not in x[1][:1500] or x[1].startswith(b"%PDF"):
                if not v.get("fields"):
                    rows[u] = {"error": "no eligible HTML"}
            else:
                got = extract(x[0], x[1].decode(errors="replace"))
                rows[u] = dict(got, source="direct", final=x[0])
        except (Hold, TemporaryOutage):
            raise
        except Exception as e:
            if type(e).__name__ in transient:
                temp.append(u)
            if not v.get("fields"):
                rows[u] = {"error": type(e).__name__}
        save(o / "pages.json", rows)
    return temp


def documents(a, rows, docs):
    o = a.o
    temp = []
    urls = set()
    for row in rows.values():
        if not row.get("fields"):
            continue
        u = row["fields"].get("spec_sheet")
        if u:
            urls.add(u)
        urls.update(
            d["url"]
            for d in row.get("documents", [])
            if d["doc_type"] == "spec_sheet" and d["url"] in row["fields"].get("documents", [])
        )
    for u in sorted(urls):
        if (
            not u
            or not isinstance(u, str)
            or not a.allowed(u)
            or not urlsplit(u).path.lower().endswith(".pdf")
        ):
            continue
        v = docs.get(u, {})
        if (v.get("date") and (v.get("text", "").strip() or "ocr_preview" in v)) or (
            v.get("error") and v["error"] not in transient
        ):
            continue
        try:
            docs[u] = pdf(a, u)
        except (Hold, TemporaryOutage):
            raise
        except Exception as e:
            if type(e).__name__ in transient:
                temp.append(u)
            docs[u] = {"error": type(e).__name__}
        save(o / "sheets.json", docs)
    return temp


def process(r, limit=1):
    h = r["domain"]
    o = out(h)
    checkpoint(o)
    if held(o):
        offline(r)
        return
    inv = read(o / "inventory.json")
    rows = read(o / "pages.json")
    docs = read(o / "sheets.json")
    stage = "evidence review"
    reason = "Verify publisher identity, family coverage and remaining field evidence"
    a = Client(h)
    try:
        if not (o / "robots.txt").exists():
            reason = "No robots evidence. " + inv.get("reason", "")
            return
        a.robots()
        sel = selected(o)
        if not sel:
            reason = "No eligible inventory. Check publisher redirects and category sources"
            return
        tick(
            o,
            "B5",
            "sample.txt products.txt: deterministic selection, family reconciliation pending",
            "/",
        )
        temp = scan(a, sel, rows)
        if not temp and all(rows.get(u, {}).get("expanded") for u in sel):
            tick(o, "F2", "pages.json: HTML and embedded signal extraction")
        with browsers:
            try:
                asyncio.run(
                    asyncio.wait_for(routes.browser(a, rows, sel, extract, limit), timeout=600)
                )
            except Hold:
                raise
            except Exception as e:
                save(o / "browser-failure.json", {"error": type(e).__name__, "time": time.time()})
                if type(e).__name__ in transient:
                    temp.append("browser")
                reason = "Browser check needs review: " + type(e).__name__
        temp += documents(a, {u: rows[u] for u in sel if u in rows}, docs)
        terms(a)
        if temp:
            save(o / "pending.json", temp)
            reason = "Temporary failures, see pending.json"
            stage = retry(o, "sample", reason)
    except Hold as e:
        reason = str(e)
        stage = "access hold"
        save(o / "access-hold.json", {"reason": reason, "time": time.time()})
    except Exception as e:
        reason = type(e).__name__ + " at " + str(traceback.extract_tb(e.__traceback__)[-1].lineno)
        if type(e).__name__ in transient:
            stage = retry(o, "sample", reason)
    finally:
        a.c.close()
        apply(o, rows, docs, reason, stage)


def retry_missing_proof(o):
    state = read(o / "discovery-state.json")
    if state.get("reason") != "Browser check needs review: ValueError" or held(o):
        return
    if (o / "routes.json").exists() or not (o / "progress.log").exists():
        return
    if "F2 invalid" not in (o / "progress.log").read_text():
        return
    if gate.checklist_state(o.parent).get("F2") == "invalid":
        tick(o, "F2", "structured-data probe must be repeated", "!")
    state.update(stage="repair queued", reason="Repeat F2 after correcting evidence write order")
    if (o / "false-hold-history.json").exists():
        state["updated"] = 0
    save(o / "discovery-state.json", state)


def restore_false_hold(o):
    # Only legacy parser failures with a confirmed empty Retry-After field.
    previous = read(o / "access-hold.json")
    if previous.get("reason") != "Browser check needs review: ValueError":
        return
    if read(o / "inventory.json").get("reason") != "sample queued":
        return
    if routes.held(o, read(o / "routes.json")):
        return
    if (
        not (o / "requests.log").exists()
        or not (o / "progress.log").exists()
        or (o / "false-hold-history.json").exists()
    ):
        return
    lines = (o / "requests.log").read_text().splitlines()
    if not any(
        len(line.split()) > 3 and line.lower().endswith(".pdf ") and line.split()[1] == "200"
        for line in lines
    ):
        return
    if not all(
        len(line.split()) >= 3 and line.endswith(" ") and line.split()[1] in ("200", "301", "302")
        for line in lines
    ):
        return
    if "F2 invalid" not in (o / "progress.log").read_text():
        return
    (o / "access-hold.json").rename(o / "false-hold-history.json")


def retry_order(items, now):
    def priority(r):
        try:
            state = read(out(r["domain"]) / "discovery-state.json")
        except (OSError, ValueError):
            return (2, 0)
        due = state.get("next_utc")
        if state.get("stage") == "retry scheduled" and due and due <= now:
            return (0, due)
        if state.get("stage") == "repair queued":
            return (1, state.get("updated", 0))
        return (2, 0)

    return sorted(items, key=priority)
