"""Catalog data quality: check stored product fields against the manufacturer's own page.

One product page per row (shared cache with spec-resolve), facts pulled deterministically,
one finding per (product, field) with a verdict and the evidence behind it:

- confirmed     the page states the stored value
- corrected     the page states a different value; `proposed` + evidence (for Codex to apply)
- conflict      stored and page disagree in a way a script should not settle (review packet)
- unverifiable  the page does not state the field

Zero model calls. Read-only: outputs are CSV/JSON files, nothing is written to Catalog.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import html as htmllib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .family_explode import page_parts
from .spec_resolve import (
    _ANCHOR,
    _HREF_ATTR,
    _TITLE_ATTR,
    key_pattern,
    placeholder_reason,
    usable_key,
)

_JSONLD = re.compile(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', re.I | re.S)
_META = re.compile(r'<meta[^>]+(?:property|name)=["\']([^"\']+)["\'][^>]*content=["\']([^"\']*)',
                   re.I)
_H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
_TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
_DROP = re.compile(r"<(script|style|noscript|svg)\b.*?</\1>", re.I | re.S)
_TAG = re.compile(r"<[^>]+>")
_CRUMB_NAV = re.compile(r'<(nav|ol|ul)[^>]*breadcrumb[^>]*>(.*?)</\1>', re.I | re.S)
_LIFECYCLE = re.compile(
    r"\b(discontinued|obsolete|no longer (?:available|manufactured|sold)|end of life|"
    r"replaced by|superseded by|not recommended for new designs?)\b[^.<\n]{0,80}", re.I)
_NOT_FOUND = re.compile(r"(page not found|\b404\b|product (?:is )?not found|"
                        r"can(?:'|no)t (?:be )?f(?:ou)?nd|cannot be found)", re.I)
_BOILERPLATE = re.compile(
    r"(?i)powered by|sign in|log ?in|access denied|just a moment|\berror \d{3}\b|not allowed")
_CODE = re.compile(r"\b(?=[A-Z0-9-]*\d)[A-Z0-9][A-Z0-9-]{3,}\b")
_WORDS = re.compile(r"[a-z0-9]+")
_STOP = {"the", "and", "for", "with", "of", "a", "an", "in", "to", "by"}


_HEADER_WORDS = {"VALUE", "VALUES", "CATALOG NUMBER", "PART NUMBER", "SKU", "ITEM", "MODEL"}


def _text(fragment: str) -> str:
    t = _TAG.sub(" ", fragment or "")
    for _ in range(3):  # sites double-escape (&amp;amp;)
        t = htmllib.unescape(t)
    return re.sub(r"\s+", " ", t).strip()


def _jsonld_nodes(page_html: str) -> list[dict]:
    out: list[dict] = []

    def walk(n: Any) -> None:
        if isinstance(n, list):
            for x in n:
                walk(x)
        elif isinstance(n, dict):
            out.append(n)
            for k in ("@graph", "itemListElement", "offers", "isVariantOf", "hasVariant"):
                if k in n:
                    walk(n[k])

    for block in _JSONLD.findall(page_html or ""):
        try:
            walk(json.loads(block.strip()))
        except ValueError:
            continue
    return out


def _types(n: dict) -> set[str]:
    t = n.get("@type")
    return {str(x).lower() for x in (t if isinstance(t, list) else [t])}


def page_facts(page_html: str, url: str) -> dict[str, Any]:
    """What the manufacturer's page states about the product, from structured data first."""
    nodes = _jsonld_nodes(page_html)
    prods = [n for n in nodes if _types(n) & {"product", "productmodel", "productgroup"}]
    meta = {k.lower(): htmllib.unescape(v) for k, v in _META.findall(page_html or "")}
    crumbs: list[str] = []
    for n in nodes:
        if "breadcrumblist" in _types(n):
            items = sorted((i for i in n.get("itemListElement", []) if isinstance(i, dict)),
                           key=lambda i: int(i.get("position") or 0))
            crumbs = [str(i.get("name") or (i.get("item") or {}).get("name", "")).strip()
                      for i in items]
    if not crumbs and (m := _CRUMB_NAV.search(page_html or "")):
        crumbs = [_text(li) for li in re.findall(r"<(?:li|a)\b[^>]*>(.*?)</(?:li|a)>", m.group(2),
                                                 re.I | re.S)]
    crumbs = [_text(c) for c in crumbs]
    crumbs = [c for c in crumbs if c and c.strip(". ") and c.lower() not in {"home", "products"}]
    ids: set[str] = set()
    names: list[str] = []
    images: list[str] = []
    brand = ""
    discontinued = False
    for p in prods:
        offers = p.get("offers")
        for o in offers if isinstance(offers, list) else [offers]:
            if isinstance(o, dict) and "discontinued" in str(o.get("availability", "")).lower():
                discontinued = True
        for k in ("sku", "mpn", "productID", "model"):
            v = p.get(k)
            if isinstance(v, str) and usable_key(v):
                ids.add(v.strip())
        if p.get("name"):
            names.append(_text(str(p["name"])))
        img = p.get("image")
        img = img[0] if isinstance(img, list) and img else img
        img = img.get("url") if isinstance(img, dict) else img
        if isinstance(img, str):
            images.append(img)
        b = p.get("brand")
        brand = brand or (b.get("name") if isinstance(b, dict) else str(b or ""))
    h1 = _text(m.group(1)) if (m := _H1.search(page_html or "")) else ""
    title = _text(m.group(1)) if (m := _TITLE.search(page_html or "")) else ""
    # a structured name that is only an id, or shares nothing with the page heading/title,
    # is site boilerplate ("Powered By ..."), not the product name
    names = [n for n in names if n.upper() not in {i.upper() for i in ids}
             and not _BOILERPLATE.search(n)
             and (not (h1 or title) or _similar(n, h1 + " " + title) > 0)]
    visible = _text(_DROP.sub(" ", page_html or ""))
    source, parts = page_parts(page_html, url)
    parts = [p for p in parts if str(p["catalog_number"]).upper() not in _HEADER_WORDS]
    part_specs = {str(p["catalog_number"]).upper(): p["specs"] for p in parts}
    return {
        "ids": sorted(ids),
        "name": next((n for n in [*names, h1, meta.get("og:title", ""), title]
                      if n and not _BOILERPLATE.search(n) and not _NOT_FOUND.search(n)), ""),
        "brand": brand, "category": " > ".join(crumbs),
        "image": (images or [meta.get("og:image", "")])[0],
        "parts": [p["catalog_number"] for p in parts], "parts_source": source,
        "part_specs": part_specs, "documents": page_documents(page_html, url),
        "lifecycle": "schema availability: Discontinued" if discontinued else "",
        "not_found": bool(_NOT_FOUND.search(title + " " + h1)), "visible": visible,
    }


def _own_lifecycle(visible: str, sku: str, name: str) -> str:
    """A discontinued/replaced notice about THIS product: within 150 chars of its code or name.
    Menu labels ("Discontinued Products") and notices about other parts do not count."""
    anchors = [m.start() for k in (sku, name) if k and len(k) > 3
               for m in re.finditer(re.escape(k), visible, re.I)]
    for m in _LIFECYCLE.finditer(visible):
        if re.match(r"(?i)discontinued products?\b", m.group(0)):
            continue
        named = {c for c in _CODE.findall(m.group(0).upper()) if not c.isalpha()}
        if named and sku.upper() not in named and not re.search(
                r"(?i)(replaced|superseded) by", m.group(0)):
            continue  # a notice about another listed part, not this one
        if any(abs(m.start() - a) <= 150 for a in anchors):
            return m.group(0).strip()
    return ""


# Order matters: first match wins. Types follow what reps ask for; Catalog stores
# spec_sheet as kind=spec_sheet and everything else as kind=other with this subtype.
_DOC_TYPES = [
    ("sds", r"\b(m?sds|safety data)\b"),
    ("installation", r"install|instruction|mounting|assembly|\biom\b|\bisn\b"),
    ("manual", r"manual|user guide|owner|operation|programming|quick ?start|handbook"),
    ("drawing_cad", r"drawing|dimension|\bcad\b|\.dwg|\.dxf|\.stp|\.step|\b3d\b|revit|\bbim\b|"
                    r"\.rfa\b|\.ies\b|photometr"),
    ("certificate", r"certif|declaration|conformity|\breach\b|\brohs\b|compliance|\bul\b|"
                    r"\bcsa\b|\bce\b|\betl\b|environmental product|\bepd\b|warranty"),
    ("spec_sheet", r"spec|data ?sheet|cut ?sheet|tech ?sheet|submittal|product data|"
                   r"technical data|tds"),
    ("catalog", r"catalog|brochure|selection guide|price ?list"),
]
_DOC_LINK = re.compile(r"\.(pdf|dwg|dxf|stp|step|zip|rfa|ies)(\?|$)|documentdelivery|"
                       r"download\.aspx|/(download|document|literature|asset)s?/", re.I)


def page_documents(page_html: str, url: str) -> list[dict[str, str]]:
    """Every document the product page links, typed by its label and file name."""
    from urllib.parse import parse_qs, urljoin, urlsplit
    docs: dict[str, dict[str, str]] = {}
    for attrs, text in _ANCHOR.findall(page_html or ""):
        m = _HREF_ATTR.search(attrs)
        if not m:
            continue
        link = urljoin(url, htmllib.unescape(m.group(1).strip()))
        if not _DOC_LINK.search(link):
            continue
        t = _TITLE_ATTR.search(attrs)
        label = _text(text + " " + (t.group(1) if t else ""))
        q = {k.lower(): v for k, v in parse_qs(urlsplit(link).query).items()}
        stated = next((q[k][0] for k in ("asset_type", "doctype", "doc_type")
                       if q.get(k)), "")  # the site's own document type wins over guessing
        probe = (stated or label + " " + link.rsplit("/", 1)[-1].split("?")[0]).lower()
        kind = next((k for k, rx in _DOC_TYPES if re.search(rx, probe)), "other")
        d = docs.setdefault(link.split("#")[0], {"doc_type": kind, "label": label[:120],
                                                  "url": link.split("#")[0]})
        if len(label) > len(d["label"]):
            d["label"] = label[:120]
    return list(docs.values())


_SPEC_PAIR = re.compile(r"<tr\b[^>]*>\s*<t[hd]\b[^>]*>[^<]{2,60}</t[hd]>\s*"
                        r"<td\b[^>]*>[^<]{1,80}</td>|<dt\b", re.I)


def _names_sku(doc: dict[str, str], sku: str) -> bool:
    """File name or label names this SKU: as a whole token (QO120-spec.pdf, QO120_ds.pdf),
    or exactly in the label. A longer code (QO120H-spec.pdf) does not count."""
    if not usable_key(sku):
        return False
    name = doc["url"].split("?")[0].rsplit("/", 1)[-1].rsplit(".", 1)[0].upper()
    s = re.sub(r"[^A-Z0-9]", "", sku.upper())
    tokens = re.split(r"[_\s.]+|-(?=[A-Z]{2,}\b)", name)
    return any(re.sub(r"[^A-Z0-9]", "", t) == s for t in tokens) or bool(
        key_pattern(sku).search(doc["label"].upper()))


def spec_value_count(page_html: str, sku: str, facts: dict[str, Any]) -> int:
    """How many label:value specs the page itself states (its own table rows, definition
    lists, JSON-LD additionalProperty, or this part's row in a parts table)."""
    n = len(_SPEC_PAIR.findall(page_html or ""))
    n += sum(len(x.get("additionalProperty") or []) for x in _jsonld_nodes(page_html)
             if isinstance(x.get("additionalProperty"), list))
    n += len(facts.get("part_specs", {}).get(sku.upper(), {}))
    return n


def _similar(a: str, b: str) -> float:
    wa = {w for w in _WORDS.findall(a.lower()) if w not in _STOP}
    wb = {w for w in _WORDS.findall(b.lower()) if w not in _STOP}
    return len(wa & wb) / max(1, min(len(wa), len(wb))) if wa and wb else 0.0


def check_row(row: dict[str, str], facts: dict[str, Any] | None, page_html: str = ""
              ) -> list[dict[str, str]]:
    """One finding per field this row and its page can speak to."""
    out: list[dict[str, str]] = []

    def add(field: str, verdict: str, current: str, proposed: str, rule: str, evidence: str
            ) -> None:
        out.append({"product_id": row.get("product_id", ""),
                    "manufacturer_id": row.get("manufacturer_id", ""),
                    "manufacturer": row.get("manufacturer", ""), "field": field,
                    "verdict": verdict, "current": current, "proposed": proposed, "rule": rule,
                    "evidence_url": row.get("product_url", ""), "evidence": evidence[:240]})

    sku = (row.get("sku") or "").strip()
    reason = placeholder_reason(row)
    if reason in ("placeholder_sku", "fabricated_example_domain_url"):
        add("identity", "conflict", sku, "", "placeholder_row", reason or "")
        return out
    if facts is None:
        add("product_url", "unverifiable", row.get("product_url", ""), "", "page_not_fetched", "")
        return out
    if facts["not_found"]:
        add("product_url", "conflict", row.get("product_url", ""), "", "page_not_found",
            facts["name"])
        return out

    # SKU: printed as visible text on its own page, or stated in structured data.
    printed = bool(sku and usable_key(sku) and key_pattern(sku).search(facts["visible"].upper()))
    stated = [i for i in facts["ids"] if i.upper() == sku.upper()]
    if printed or stated:
        add("sku", "confirmed", sku, sku, "sku_on_own_page",
            "structured data" if stated else "visible page text")
    elif len(facts["ids"]) == 1:
        add("sku", "corrected", sku, facts["ids"][0], "page_states_one_identifier",
            f"JSON-LD sku/mpn = {facts['ids'][0]}")
    elif len(facts["parts"]) == 1:
        add("sku", "corrected", sku, facts["parts"][0], "page_lists_one_part",
            f"only part in {facts['parts_source']}")
    elif facts["parts"]:
        add("sku", "corrected", sku, "|".join(facts["parts"][:50]), "family_page_explode",
            f"{len(facts['parts'])} parts in {facts['parts_source']}; family row is not a part")
    elif sku and sku.lower() in (page_html or "").lower():
        add("sku", "conflict", sku, "", "sku_only_in_markup",
            "SKU appears only in markup (image/URL/attribute), not as a printed part number")
    else:
        add("sku", "unverifiable", sku, "", "sku_not_on_page", "")

    name = (row.get("product_name") or "").strip()
    if facts["name"]:
        s = _similar(name, facts["name"])
        if name and usable_key(name) and re.sub(r"\W", "", name).upper() == re.sub(
                r"\W", "", sku).upper():
            add("product_name", "corrected", name, facts["name"], "stored_name_is_the_code", "")
        elif s >= 0.5:
            add("product_name", "confirmed", name, facts["name"], "name_matches_page", f"{s:.2f}")
        elif not name or re.fullmatch(r"(?i)product\s*\w{0,3}", name):
            add("product_name", "corrected", name, facts["name"], "page_name_fills_blank", "")
        else:
            add("product_name", "conflict", name, facts["name"], "name_differs_from_page",
                f"overlap {s:.2f}")

    if "category" in row and facts["category"]:
        cat = (row.get("category") or "").strip()
        if not cat:
            add("category", "corrected", cat, facts["category"], "breadcrumb_fills_blank", "")
        elif _similar(cat, facts["category"]) >= 0.5:
            add("category", "confirmed", cat, facts["category"], "category_in_breadcrumb", "")
        else:
            add("category", "conflict", cat, facts["category"], "category_differs_from_breadcrumb",
                "")

    if "image_url" in row and facts["image"]:
        img = (row.get("image_url") or "").strip()
        verdict = "confirmed" if img and img.split("?")[0] == facts["image"].split("?")[0] else (
            "corrected" if not img else "conflict")
        add("image_url", verdict, img, facts["image"], "page_primary_image", "")

    # Spec sheet: only rows without one. spec-resolve proves PDF links (exact code on a page);
    # here the page's own document list, else the page itself as the fallback sheet.
    if "current_spec_sheet_url" in row and not (row.get("current_spec_sheet_url") or "").strip():
        specs = [d for d in facts["documents"] if d["doc_type"] == "spec_sheet"]
        named = [d for d in specs if _names_sku(d, sku)]
        n = spec_value_count(page_html, sku, facts)
        if named:
            add("spec_sheet_url", "corrected", "", named[0]["url"],
                "page_links_sheet_named_for_sku", named[0]["label"])
        elif specs:
            add("spec_sheet_url", "conflict", "", specs[0]["url"], "page_links_sheet_unproven",
                "run spec-resolve to prove the code is printed in it")
        elif printed and n >= 5:
            add("spec_sheet_url", "corrected", "", row.get("product_url", ""),
                "product_page_as_spec_sheet", f"no sheet published; page states {n} specs")
        else:
            add("spec_sheet_url", "unverifiable", "", "", "no_sheet_no_page_specs", f"{n} specs")
    life = facts["lifecycle"] or _own_lifecycle(facts["visible"], sku, facts["name"])
    if life:
        facts = dict(facts, lifecycle=life)
        add("lifecycle", "conflict", "active", facts["lifecycle"], "page_lifecycle_notice",
            facts["lifecycle"])
    return out


def _sample(rows: list[dict[str, str]], per_mfr: int | None, seed: int) -> list[dict[str, str]]:
    if not per_mfr:
        return rows
    by: dict[str, list] = defaultdict(list)
    for r in rows:
        by[r.get("manufacturer", "")].append(r)
    rng = random.Random(seed)
    return [r for g in by.values() for r in (rng.sample(g, per_mfr) if len(g) > per_mfr else g)]


async def _fetch_missing(rows: list[dict[str, str]], cache: Path, delay: float,
                         browser_fallback: bool) -> dict[str, int]:
    import contextlib

    import httpx

    from .catalog_ops import _DEFAULT_HEADERS
    from .spec_resolve import Fetcher

    async with contextlib.AsyncExitStack() as stack:
        client = await stack.enter_async_context(
            httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True))
        f = Fetcher(client, cache, delay=delay)
        async def fetch(url: str) -> None:
            status, _, _ = await f.get(url, suffix=".html")
            if browser_fallback and status in (0, 401, 403):
                from .playwright_fetch import fallback_browser
                async with fallback_browser() as browser:
                    worker = Fetcher(client, cache, browser=browser, blocked=f.blocked)
                    await worker._via_browser(url, ".html")

        urls = dict.fromkeys(r.get("product_url", "").strip() for r in rows)
        await asyncio.gather(*(fetch(url) for url in urls if url.startswith("http")))
        return dict(f.blocked) | {"requests": f.requests}


def verify_csv(input_csv: Path, cache: Path, out_dir: Path, *, per_mfr: int | None = None,
               seed: int = 0, fetch: bool = False, delay: float = 0.0,
               browser_fallback: bool = False) -> dict[str, Any]:
    with input_csv.open(newline="", encoding="utf-8") as fh:
        rows = _sample(list(csv.DictReader(fh)), per_mfr, seed)
    net = asyncio.run(_fetch_missing(rows, cache, delay, browser_fallback)) if fetch else {}
    findings: list[dict[str, str]] = []
    documents: list[dict[str, str]] = []
    for r in rows:
        url = (r.get("product_url") or "").strip()
        key = cache / hashlib.sha256(url.encode()).hexdigest()[:24]
        page = next((p for p in (key.with_suffix(".rendered.html"), key.with_suffix(".html"))
                     if p.exists()), None)
        html = page.read_text(errors="replace") if page else ""
        facts = page_facts(html, url) if html else None
        findings += check_row(r, facts, html)
        for d in (facts or {}).get("documents", []):
            documents.append({"product_id": r.get("product_id", ""),
                              "manufacturer": r.get("manufacturer", ""), "sku": r.get("sku", ""),
                              "kind": "spec_sheet" if d["doc_type"] == "spec_sheet" else "other",
                              **d, "source_page": url})
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = ["product_id", "manufacturer_id", "manufacturer", "field", "verdict", "current",
              "proposed", "rule", "evidence_url", "evidence"]
    for name, data in (("findings.csv", findings),
                       ("corrections.csv", [x for x in findings if x["verdict"] == "corrected"]),
                       ("review.csv", [x for x in findings if x["verdict"] == "conflict"])):
        with (out_dir / name).open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(data)
    with (out_dir / "documents.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["product_id", "manufacturer", "sku", "kind", "doc_type",
                                           "label", "url", "source_page"])
        w.writeheader()
        w.writerows(documents)
    quality: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(Counter))
    for x in findings:
        quality[x["manufacturer"]][x["field"]][x["verdict"]] += 1
    summary = {"rows": len(rows), "seed": seed, "per_manufacturer_sample": per_mfr,
               "findings": len(findings),
               "documents": dict(Counter(d["doc_type"] for d in documents)),
               "products_with_documents": len({d["product_id"] for d in documents}),
               "by_verdict": dict(Counter(x["verdict"] for x in findings)),
               "by_rule": dict(Counter(x["rule"] for x in findings).most_common()),
               "network": net,
               "quality": {m: {f: dict(c) for f, c in fs.items()} for m, fs in quality.items()}}
    (out_dir / "quality.json").write_text(json.dumps(summary, indent=1))
    return {k: v for k, v in summary.items() if k != "quality"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="verify", description=__doc__.split("\n")[0])
    ap.add_argument("--input", required=True,
                    help="CSV export: product_id, manufacturer, sku, product_name, product_url; "
                         "optional category, image_url, manufacturer_id")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--cache", default="runs/_cache/spec-resolve")
    ap.add_argument("--sample", type=int, help="random rows per manufacturer (seeded)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fetch", action="store_true", help="fetch product pages not in the cache")
    ap.add_argument("--delay", type=float, default=0.0)
    ap.add_argument("--browser-fallback", action="store_true")
    a = ap.parse_args(argv)
    print(json.dumps(verify_csv(Path(a.input), Path(a.cache), Path(a.out_dir), per_mfr=a.sample,
                                seed=a.seed, fetch=a.fetch, delay=a.delay,
                                browser_fallback=a.browser_fallback), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
