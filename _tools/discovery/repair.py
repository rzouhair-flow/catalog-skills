"""Reconcile actual evidence against the current checklist after each repair pass."""

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import time
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from _tools import discovery_report as dr
from _tools import gate, host_capacity
from bs4 import BeautifulSoup

from .field_review import review
from .inventory import save, tick


def read(p):
    return json.loads(p.read_text()) if p.is_file() else {}


def selected(o):
    if not (o / "products.txt").exists():
        return []
    expected = dr.product_sample(dr.inventory(o))
    sample = o / "sample.txt"
    if not sample.exists() or sample.read_text().splitlines() != expected:
        dr.sample(o)
    assert sample.read_text().splitlines() == expected
    return expected


def terms(a):
    o = a.o
    if (o / "terms.json").exists():
        return
    for u in read(o / "home.json").get("links", []):
        if (
            not re.search(r"/terms(?:-|/|$)|/conditions-of-use", urlsplit(u).path, re.I)
            or not a.allowed(u)
            or urlsplit(u).query
        ):
            continue
        try:
            x = a.fetch(u)
        except (OSError, httpx.HTTPError):
            continue
        if x:
            s = BeautifulSoup(x[1], "lxml")
            for tag in s.select("nav,header,footer,script,style"):
                tag.decompose()
            text = s.get_text(" ", strip=True)
            if len(text) > 500 and re.search("terms (?:of|and)", text, re.I):
                clauses = [
                    v.strip()
                    for v in re.split(r"(?<=[.!?])\s+", text)
                    if re.search(
                        r"scrap|crawl|robots?|automated|commercial use|reproduc|copying|deep.link",
                        v,
                        re.I,
                    )
                ]
                save(o / "terms.json", {"url": x[0], "chars": len(text), "clauses": clauses})
                if clauses:
                    tick(o, "A4", "terms.json: matched clauses quoted verbatim")
        break


def pdf(a, u):
    x = a.fetch(u, 40000000)
    if not x or not x[1].startswith(b"%PDF"):
        return {"error": "not a readable PDF"}
    from .evidence import pdf_fields

    raw = x[1]
    text = subprocess.run(
        ["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True, timeout=30, check=True
    ).stdout.decode(errors="replace")
    result = {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "date": datetime.now(UTC).isoformat(),
        "text": text,
        "chars": len(text),
        "fields": pdf_fields(text),
    }
    if not text.strip() and shutil.which("tesseract") and shutil.which("pdftoppm"):
        with tempfile.TemporaryDirectory(dir=a.o) as d:
            prefix = str(Path(d) / "sheet")
            subprocess.run(
                ["pdftoppm", "-r", "200", "-f", "1", "-l", "3", "-png", "-", prefix],
                input=raw,
                capture_output=True,
                timeout=45,
                check=True,
            )
            result["ocr_preview"] = [
                subprocess.run(
                    ["tesseract", str(p), "stdout"], timeout=40, capture_output=True
                ).stdout.decode(errors="replace")
                for p in Path(d).glob("*.png")
            ]
            result["review"] = "OCR preview only. Confirm identifiers and remaining pages visually."
    return result


def gap_reason(key, reason, missing, errors):
    if key.startswith("P") and key[1:].isdigit():
        field = list(dr.FIELDS)[int(key[1:]) - 1]
        return (
            "; ".join(x for x in errors if x.startswith(field + " "))
            or "Verify page and PDF coverage for " + field
        )
    if key in ("B5", "C0", "G3", "G5"):
        return f"{missing} unread URLs. Check families, evidence and absences."
    return {
        "A1": "Check missing catalog workspace or coverage export",
        "A2": "Publisher identity unconfirmed",
        "A4": "Identify official terms and verify limiting clauses",
        "B1": "Verify map index and outstanding child maps",
        "F6": "Needs ten independently verified reference products and funded model settings",
        "F12": "Compare Chrome 143 and CatalogSkills on the same product",
        "F11": "Verify clean and warm Obscura session proof before visible MCP",
        "F9": "Check route evidence and access status",
        "F10": "Need matching published SKU/name and measured clean browser loads",
        "E5": "Check OCR results visually",
        "E6": "Visual PDF review pending",
        "F8": "Verify outage rules and isolation before scaling",
    }.get(key, reason)


def reconcile(o, rows, docs, reason, stage):
    h = o.parents[1].name
    sel = selected(o)
    pages = {u: rows[u] for u in sel if rows.get(u, {}).get("fields")}
    missing = len(sel) - len(pages)
    proof = review(o, rows, docs, reason)
    counts = read(o / "field-counts.json")
    linked = defaultdict(list)
    for u, row in pages.items():
        for key in ("spec_sheet", "documents"):
            vals = row["fields"].get(key, [])
            for v in vals if isinstance(vals, list) else [vals]:
                if (
                    isinstance(v, str)
                    and v.startswith(("https://", "http://"))
                    and u not in linked[v]
                ):
                    linked[v].append(u)
    save(
        o / "document-map.json",
        {
            k: {"pages": v, "shared": len(v) > 1, "read": bool(docs.get(k, {}).get("sha256"))}
            for k, v in linked.items()
        },
    )
    if pages and not missing and all("documents" in v for v in pages.values()):
        typed = {
            d["url"]: d["doc_type"]
            for v in pages.values()
            for d in v["documents"]
            if d["url"] in linked
        }
        unassigned = sorted(set(docs) - set(linked))
        save(
            o / "document-types.json",
            {"types": typed, "counts": dict(Counter(typed.values())), "unassigned": unassigned},
        )
        if linked and set(linked) == set(typed):
            proof["D4"] = (
                "document-map.json document-types.json: product links, shared and unassigned files"
            )
            if all(k in docs and docs[k].get("sha256") for k in linked):
                proof["D5"] = "sheets.json document-map.json: all mapped files returned PDF bytes"
        sheets = [k for k, t in typed.items() if t == "spec_sheet"]
        if sheets and all(docs.get(k, {}).get("sha256") for k in sheets):
            save(o / "sheet-coverage.json", {k: linked[k] for k in sheets})
            proof["E1"] = "sheet-coverage.json sheets.json: mapped and opened sampled sheets"
    if pages and not missing and all(v.get("expanded") for v in pages.values()):
        proof["F2"] = (
            "pages.json: structured data and embedded SKU extraction attempted on entire sample"
        )
    if docs and all(v.get("sha256") and v.get("date") and "text" in v for v in docs.values()):
        proof["E7"] = "sheets.json: dated text, URLs and hashes. No retained binaries"
    route = read(o / "routes.json")
    try:
        if route and (o / "obscura.json").exists() and gate.profile_evidence(o):
            proof["F11"] = "obscura.json routes.json: clean and warm native profile verified"
            if gate.profile_evidence(o, compare=True):
                proof["F12"] = "obscura.json routes.json: same-product UA comparison verified"
        if route and gate.route_evidence(o):
            proof["F9"] = "routes.json fallback.log: same sample and measured route outcomes"
    except (OSError, ValueError):
        pass
    try:
        width = host_capacity.capacity(o)
        proof["F10"] = "capacity.json: measured navigation and identity"
    except (ValueError, OSError):
        width = None
    suggestion = (
        "Pursue named fields only after identity and document verification"
        if pages
        else "Skip pending verified access and a product inventory"
    )
    summary = f"{len(pages)}/{len(sel)} candidate pages read, "
    summary += f"{len(docs)} sheet attempts, width {width or 'unverified'}. Hold."
    (o / "worth.md").write_text(
        f"# {h}\n\n{summary}\n{suggestion}. {reason}\n\nSee field-counts.json, "
        "document-map.json and gaps.json.\n"
        + json.dumps(
            {
                "fields": counts,
                "inventory": read(o / "inventory.json"),
                "methods": route,
                "capacity": read(o / "capacity.json"),
                "terms": read(o / "terms.json"),
            },
            indent=2,
        )
    )
    proof["G4"] = "worth.md: bounded recommendation"
    if route and pages:
        proof["G2"] = (
            "worth.md field-counts.json document-map.json: source counts, methods, holds and gaps"
        )
    for key, prooftext in proof.items():
        tick(o, key, prooftext)
    states = gate.checklist_state(o.parent)
    for key in states:
        if key in proof:
            continue
        if (
            key.startswith("P")
            or key in {"C0", "C1", "C3", "C4", "C5", "G5", "F9", "F10", "F11", "F12", "E7"}
        ) and states[key] in ("verified", "invalid"):
            tick(o, key, "evidence incomplete after recheck", "!")
    states = gate.checklist_state(o.parent)
    lines = {k: v for _, k, v in gate.ITEM.findall(gate.checklist(o.parent)[1])}
    gaps = {
        k: {"action": lines[k], "reason": gap_reason(k, reason, missing, counts["errors"])}
        for k in gate.unfinished(o.parent)
    }
    save(o / "gaps.json", gaps)
    (o / "check.md").write_text(f"fail: {len(gaps)} unresolved. {reason}\n")
    state = {
        "host": h,
        "stage": stage,
        "reason": reason,
        "attempts": len(rows),
        "pages": len(pages),
        "pdf": sum("sha256" in v for v in docs.values()),
        "routes": states["F9"],
        "verified": list(states.values()).count("verified"),
        "remaining": len(gaps),
        "sample": len(sel),
        "unread": missing,
        "updated": time.time(),
    }
    with (o.parents[1] / "skill-gaps.md").open("a") as f:
        print(
            "\n",
            datetime.now(UTC).isoformat(),
            stage,
            reason,
            "See 00_worth/output/gaps.json for remaining work.",
            file=f,
        )
    return state
