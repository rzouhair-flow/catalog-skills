"""Survey a manufacturer site and write its recipe: for every product field, the routes that
reach it on THIS site, each proved on sampled products, plus written instructions for a
browser agent. No URL is ever composed: every route reads something the page states.

    python -m catalog_skills.site_survey survey --site https://www.hubbell.com \
        [--urls urls.txt] [--sample 30] --out manufacturers/<slug>/03_survey/output
    python -m catalog_skills.site_survey check --recipe manufacturers/<slug>/03_survey/output/<host>.json \
        --urls unseen.txt          # apply the recipe to unseen products, score each field
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import html as htmllib
import json
import random
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup, Tag

from .catalog_ops import _CONTROLS, _DEFAULT_HEADERS
from .domain_memory import is_cloudflare_or_waf_html
from .spec_resolve import Fetcher
from .spec_values import is_store_field
from .verify import (
    _DOC_LINK,
    _DOC_TYPES,
    _jsonld_nodes,
    _types,
    page_documents,
    page_facts,
    spec_value_count,
)

FIELDS = ["sku", "name", "category", "image", "specs", "spec_sheet", "installation",
          "manual", "drawing_cad", "certificate", "sds", "catalog", "lifecycle", "children", "etim"]
_ETIM = re.compile(r"\bE[CF]\d{6}\b|\bETIM\b[^<]{0,40}?\b\d\.\d\b")
DOC_FIELDS = {"spec_sheet", "installation", "manual", "drawing_cad", "certificate", "sds",
              "catalog"}
PROVEN = 0.9  # a route covering >= 90% of the sample is "proven"; else "partial"
# A per-product field whose route gives the same value on >= 80% of the sampled products
# reads site furniture (brand logo, mega menu, "Brand > name" breadcrumb), not product data.
FURNITURE = 0.8
PER_PRODUCT = {"sku", "name", "category", "image", "specs", *DOC_FIELDS}

_STATE_KEYS = ("sku", "mpn", "partNumber", "part_number", "catalogNumber", "catalog_number",
               "productCode", "product_code", "itemNumber", "modelNumber", "orderCode",
               "materialNumber", "productId")
# also legacy ERP keys like "iitm_item" / "itemid" (PECO keeps them in a data-details attr)
_STATE_ID = re.compile(r'"(' + "|".join(_STATE_KEYS) + r'|[a-z]+_item|item_?id|item_?no)"'
                       r'\s*:\s*"([^"\\]{3,40})"')
_STATE_PDF = re.compile(r'(?:https?:)?//[^\s"\'<>()\\]+?\.pdf\b', re.I)
_STATE_TYPE = re.compile(r'"([A-Z][A-Z_]{3,40})"')
_STATE_SPEC = re.compile(r'"(?:name|label|attributeName|key)"\s*:\s*"([^"]{2,60})"\s*,\s*'
                         r'"(?:value|values|attributeValue|displayValue)"\s*:\s*["\[]')
_SPEC_COMPONENT = re.compile(r"<(spec-table|product-specs?|specifications?)\b", re.I)
_DL_PAIR = re.compile(r"<dt\b[^>]*>[^<]{2,60}</dt>\s*<dd\b", re.I)
_SECTION = re.compile(r"<(h2|h3|h4|button|summary)\b[^>]*>\s*([^<]{3,40}?)\s*</\1>", re.I)
_DOC_SECTION_WORDS = re.compile(r"document|download|resource|literature|technical|spec|"
                                r"install|manual|support|asset|file", re.I)
_JS_SHELL = re.compile(r"__NEXT_DATA__|__NUXT__|window\.__INITIAL_STATE__|self\.__next_f|"
                       r"ng-version|data-reactroot|id=\"app\"|id=\"root\"", re.I)


def _doc_type(text: str) -> str:
    probe = text.lower()
    return next((k for k, rx in _DOC_TYPES if re.search(rx, probe)), "other")


def state_documents(page_html: str, url: str) -> list[dict[str, str]]:
    """PDFs only present in the page's embedded state (JSON), typed by the label the state
    puts before them: a Next.js asset list, not an anchor."""
    text = (page_html or "").replace("\\u002F", "/").replace("\\/", "/")
    out, prev = [], 0
    for m in _STATE_PDF.finditer(text):
        window = text[max(prev, m.start() - 80):m.start()]
        prev = m.end()
        name = m.group().rsplit("/", 1)[-1]
        typed = _STATE_TYPE.findall(window)  # the state's own asset type: SPECIFICATIONS
        label = typed[-1] if typed else " ".join(re.sub(r'[{}\[\]":,]+', " ", window).split())[-60:]
        out.append({"url": urljoin(url, m.group()), "label": label,
                    "doc_type": _doc_type(label.replace("_", " ") + " " + name)})
    return out


def _href_marker(urls: list[str]) -> str:
    """The path directory most of these links share (`/specsheet/`), for a CSS selector."""
    dirs: Counter = Counter()
    depth: dict[str, int] = {}
    for u in urls:
        parts = [p for p in urlsplit(u).path.split("/")[:-1] if p]
        for i, p in enumerate(parts):
            if not re.search(r"\d{3,}", p):  # skip ids
                dirs[p] += 1
                depth[p] = max(depth.get(p, 0), i)
    shared = [p for p, k in dirs.items() if k >= 0.8 * len(urls)]
    # the deepest shared directory is the most specific: /docs/specsheet/ -> /specsheet/
    return f"/{max(shared, key=lambda p: depth[p])}/" if shared else ""


def _soup(page_html: str) -> BeautifulSoup:
    # browsers keep the first of duplicate attributes (class="a" ... class="b"); so do we
    return BeautifulSoup(page_html or "", "html.parser", on_duplicate_attribute="ignore")


_LOGO = re.compile(r"logo|placeholder|no[-_]?image|default[-_]image", re.I)
_CHROME_WORD = re.compile(r"(^|[-_])(nav|navbar|navigation|menu|megamenu|mainmenu)([-_]|$)",
                          re.I)


def _is_chrome(el: Tag) -> bool:
    if el.name in ("nav", "header", "footer"):
        return True
    names = [*(el.get("class") or []), el.get("id") or ""]
    return any(_CHROME_WORD.search(str(n)) for n in names)


def strip_chrome(page_html: str) -> str:
    """The page without navigation, header, footer and menu containers: spec-table
    candidates are never taken from there (mega menus look like label/value grids)."""
    soup = _soup(page_html)
    for el in soup.find_all(_is_chrome):
        if not el.decomposed:
            el.decompose()
    for row in soup.find_all(["tr", "dt"]):
        if row.decomposed:
            continue
        if row.name == "tr":
            cells = row.find_all(["th", "td"], recursive=False)
        else:
            cells = [row, row.find_next_sibling("dd")]
        if len(cells) == 2 and cells[1] and (
            any(cell.find(_CONTROLS) for cell in cells)
            or is_store_field(*(cell.get_text(" ", strip=True) for cell in cells))
        ):
            if row.name == "dt":
                cells[1].decompose()
            row.decompose()
    return str(soup)


def _digest(text: str) -> str:
    return hashlib.sha1(" ".join(text.split()).encode()).hexdigest()[:12]


_SKU_CSS = (".product_meta .sku", "p.catalog")  # WooCommerce; Drupal code under the h1
_SKU_ROW = re.compile(r"^(series|catalog\s*(number|no\.?|#)|model(\s*(number|no\.?|#))?)"
                      r"\s*:?$", re.I)
_DETAIL_ITEM_NUMBER = 'detail row "Item number" -> value cell'


def printed_codes(soup: BeautifulSoup) -> list[dict[str, str]]:
    """Product codes the page prints: a known code element, or a spec row labelled
    Series / Catalog Number / Catalog # / Model."""
    out = []
    for css in _SKU_CSS:
        for el in soup.select(css)[:1]:
            if 0 < len(v := el.get_text(" ", strip=True)) <= 60:
                out.append({"type": "css", "how": css, "value": v})
    for row in soup.select("tr, dl"):
        cells = row.find_all(["td", "th", "dt", "dd"], recursive=False)
        if len(cells) != 2:
            continue
        label, v = (c.get_text(" ", strip=True) for c in cells)
        if _SKU_ROW.match(label) and 0 < len(v) <= 60:
            out.append({"type": "css", "how": f'{row.name} row "{label.rstrip(": ")}" '
                        f'-> value cell', "value": v})
            break
    for cell in soup.select("div.detail_head + div.detail_content"):
        label = cell.find_previous_sibling().get_text(" ", strip=True).rstrip(": ").casefold()
        value = cell.get_text(" ", strip=True)
        if label == "item number" and 0 < len(value) <= 60 and value.casefold() not in {"0", "n/a"}:
            out.append({"type": "css", "how": _DETAIL_ITEM_NUMBER, "value": value})
            break
    return out


_HEADING_CLASS = re.compile(r"accordion-(header|button)|heading|title", re.I)


def _heading_text(el: Tag) -> str:
    if el.name in ("h1", "h2", "h3", "h4", "h5", "h6", "button", "summary", "legend") or \
            any(_HEADING_CLASS.search(c) for c in el.get("class") or []):
        t = el.get_text(" ", strip=True)
        return t if 2 <= len(t) <= 60 else ""
    return ""


def section_documents(soup: BeautifulSoup) -> dict[str, dict[str, str]]:
    """href -> the type its section states, for links whose own text is generic
    ("Download", "View"): the row label (`span.filename`, the table row) or the nearest
    section heading / accordion button / list heading. `section` is the heading that names
    the type: a route per document type that does not depend on file names."""
    out: dict[str, dict[str, str]] = {}
    for a in soup.select("a[href]"):
        href = a["href"]
        if out.get(href, {}).get("section") or not _DOC_LINK.search(href):
            continue
        labels: list[tuple[str, str]] = []  # (kind, text), nearest first
        row = a.find_parent(["tr", "li"])
        if row is not None:
            labels.append(("row", row.get_text(" ", strip=True)[:200]))
        node: Tag | None = a
        for _ in range(15):
            if node is None or node.name in ("body", "main", "[document]"):
                break
            for name in node.find_previous_siblings(limit=3):
                if not isinstance(name, Tag):
                    continue
                if "filename" in (name.get("class") or []):
                    labels.append(("row", name.get_text(" ", strip=True)))
                elif t := _heading_text(name):
                    labels.append(("heading", t))
                    break
            node = node.parent
        doc_type = next((k for _, t in labels if (k := _doc_type(t)) != "other"), "other")
        section = next((t for kind, t in labels if kind == "heading"
                        and _doc_type(t) == doc_type != "other"), "")
        if section or href not in out:  # a link repeated in a "featured" block: keep the
            out[href] = {"doc_type": doc_type, "section": section}  # sectioned copy
    return out


def observe(page_html: str, url: str) -> dict[str, list[dict[str, Any]]]:
    """For one product page: every route that yielded each field, with the value seen."""
    facts = page_facts(page_html, url)
    soup = _soup(page_html)
    obs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    nodes = _jsonld_nodes(page_html)
    prods = [n for n in nodes if _types(n) & {"product", "productmodel", "productgroup"}]
    for p in prods:
        for k in ("sku", "mpn", "productID", "model"):
            if isinstance(p.get(k), str) and p[k].strip():
                obs["sku"].append({"type": "json_ld", "how": f"Product.{k}", "value": p[k]})
        if p.get("name"):
            obs["name"].append({"type": "json_ld", "how": "Product.name", "value": p["name"]})
        if p.get("image"):
            img = p["image"][0] if isinstance(p["image"], list) and p["image"] else p["image"]
            img = img.get("url", "") if isinstance(img, dict) else img
            obs["image"].append({"type": "json_ld", "how": "Product.image", "value": str(img)})
    # page data hidden in HTML-escaped attributes (data-details="{&quot;...")
    state_html = (page_html or "") + (htmllib.unescape(page_html) if "&quot;" in (page_html or "")
                                      else "")
    for key, val in dict.fromkeys(_STATE_ID.findall(state_html)):
        obs["sku"].append({"type": "page_state", "how": f'embedded JSON key "{key}"',
                           "value": val})
    if (m := re.search(r'itemprop=["\']sku["\'][^>]*content=["\']([^"\']+)', page_html or "")):
        obs["sku"].append({"type": "css", "how": '[itemprop="sku"]@content', "value": m.group(1)})
    obs["sku"] += printed_codes(soup)
    if (m := re.search(r"<h1\b[^>]*>(.*?)</h1>", page_html or "", re.I | re.S)):
        obs["name"].append({"type": "css", "how": "h1", "value": htmllib.unescape(
            re.sub(r"<[^>]+>", " ", m.group(1))).strip()[:80]})
    if facts["category"]:
        how = ("BreadcrumbList" if any("breadcrumblist" in _types(n) for n in nodes)
               else "nav[class*=breadcrumb]")
        name = (obs["name"] or [{"value": ""}])[-1]["value"].lower()
        # "Brand > <this product>" names no category: compare what is left without the name
        rest = " > ".join(c for c in facts["category"].split(" > ") if c.lower() != name)
        obs["category"].append({"type": "json_ld" if how == "BreadcrumbList" else "css",
                                "how": how, "value": facts["category"], "key": rest})
    if (og := soup.select_one('meta[property="og:image"]')) and og.get("content"):
        img = urljoin(url, og["content"])
        obs["image"].append({"type": "css", "how": 'meta[property="og:image"]@content',
                             "value": img, "key": "logo" if _LOGO.search(img) else img})
    content = strip_chrome(page_html)
    if spec_value_count(content, "", facts) >= 5:
        how = ("<table> th/td pairs" if re.search(r"<tr\b[^>]*>\s*<t[hd]", content, re.I)
               else "dl dt/dd pairs" if _DL_PAIR.search(content) else "page text")
        obs["specs"].append({"type": "css", "how": how, "value": "≥5 spec values",
                             "key": _digest(" ".join(map(str, re.findall(
                                 r"<t[hd]\b[^>]*>([^<]{1,80})<|<d[td]\b[^>]*>([^<]{1,80})<",
                                 content))))})
    sel, rows = pair_grid(content)
    if sel:
        try:
            key = _digest(" | ".join(e.get_text(" ", strip=True) for e in _soup(content)
                                     .select(sel)))
        except Exception:  # an odd class token soupsieve cannot parse
            key = None
        obs["specs"].append({"type": "css", "how": f"{sel} (label, value)",
                             "value": f"{rows} rows", **({"key": key} if key else {})})
    state_count = sum(not is_store_field(label, "")
                      for label in _STATE_SPEC.findall(page_html or ""))
    if state_count >= 5:
        obs["specs"].append({"type": "page_state", "how": 'embedded JSON {"name","value"} list',
                             "value": f"{state_count} pairs"})
    if (m := _SPEC_COMPONENT.search(page_html or "")):
        obs["specs"].append({"type": "css", "how": f"<{m.group(1).lower()}> component",
                             "value": "present"})
    # ETIM only when the maker's own page states it (class EC000123 / feature EF000123)
    if (m := _ETIM.search(page_html or "")):
        obs["etim"].append({"type": "page_text", "how": "ETIM class/feature code on page",
                            "value": m.group(0)})
    if facts["lifecycle"]:
        obs["lifecycle"].append({"type": "json_ld", "how": "offers.availability",
                                 "value": facts["lifecycle"]})
    if facts["parts"]:
        obs["children"].append({"type": "css", "how": f"parts table ({facts['parts_source']})",
                                "value": f"{len(facts['parts'])} parts"})
    anchors = {d["url"] for d in page_documents(page_html, url)}
    sections = {urljoin(url, h).split("#")[0]: s for h, s in section_documents(soup).items()}
    for d in page_documents(page_html, url):
        sec = sections.get(d["url"], {})
        how, kind = "a[href] document link", d["doc_type"]
        if sec.get("section"):  # the site's own section heading types the link
            head = " ".join(w.rstrip("s") for w in re.findall(r"[a-z0-9]+", sec["section"].lower()))
            how, kind = f'a[href] under heading "{head}"', sec["doc_type"]
        elif kind == "other":  # generic link text ("Download"): the row label types it
            kind = sec.get("doc_type", "other")
        if kind in DOC_FIELDS:
            obs[kind].append({"type": "css", "how": how, "label": d["label"],
                              "value": d["url"]})
    for d in state_documents(page_html, url):
        if d["doc_type"] in DOC_FIELDS and d["url"] not in anchors:
            obs[d["doc_type"]].append({"type": "page_state", "how": "PDF in embedded JSON",
                                       "label": d["label"], "value": d["url"]})
    return obs


_CLASSED = re.compile(r'<(div|li|tr|dl|table)\b[^>]*\bclass="([^"]{3,200})"', re.I)
_LEAF = re.compile(r">\s*([^<>]{1,80}?)\s*<")
# a row with a control or a document link is a download/action row, not label: value
_NOT_PAIR = re.compile(r"<(button|input|form|select)\b|href=[\"'][^\"']*\.(pdf|zip|dwg|ies)\b",
                       re.I)


def _is_pair(block: str) -> bool:
    leaves = [t for t in _LEAF.findall(block) if t.strip()]
    return (len(leaves) == 2 and len(leaves[0]) <= 60 and not _NOT_PAIR.search(block)
            and not is_store_field(*leaves))


def pair_grid(page_html: str) -> tuple[str, int]:
    """A repeated block holding exactly a label and a value (div grids, li rows, the rows of
    a classed <table>): the spec layout. Returns (CSS selector, rows) for the best class."""
    html = page_html or ""
    best = ("", 0)
    by_class: dict[str, list[int]] = defaultdict(list)
    for m in _CLASSED.finditer(html):
        by_class[f"{m.group(1).lower()}|{m.group(2)}"].append(m.start())
    for key, starts in by_class.items():
        tag, cls = key.split("|", 1)
        tokens = [t for t in cls.split() if not re.search(r"[:.\[\]/]", t)][:2]
        sel = tag + "".join("." + t for t in tokens)
        if tag == "table":  # rows of the (first) table with this class
            end = html.find("</table", starts[0])
            rows = re.split(r"<tr\b", html[starts[0]:end if end > 0 else None])[1:]
            pairs = sum(_is_pair("<tr" + r) for r in rows)
            if pairs >= 5 and pairs >= 0.6 * len(rows) and pairs > best[1]:
                best = (sel + " tr", pairs)
            continue
        if len(starts) < 5:
            continue
        pairs = sum(_is_pair(html[a:min(b, a + 600)]) for a, b in
                    zip(starts, [*starts[1:], starts[-1] + 600], strict=False))
        if pairs >= 5 and pairs >= 0.6 * len(starts) and pairs > best[1]:
            best = (sel, pairs)
    return best


def _sections(page_html: str) -> list[str]:
    return [t.strip() for _, t in _SECTION.findall(page_html or "")
            if _DOC_SECTION_WORDS.search(t)]


def _url_marker(urls: list[str]) -> str:
    """A path segment most confirmed product URLs share (`/p/`, `/product/`)."""
    segs = Counter(s for u in urls for s in set(urlsplit(u).path.split("/")[1:-1])
                   if s and not re.search(r"\d", s))
    if not segs or not urls:
        return ""
    seg, k = segs.most_common(1)[0]
    return f"/{seg}/" if k >= 0.8 * len(urls) else ""


def classify_pages(pages: dict[str, str], observed: dict[str, dict]) -> tuple[dict, str]:
    """Classify pages using product identity evidence and observed URL patterns."""
    def states_id(url: str, o: dict) -> bool:
        codes = o.get("sku", [])
        if any(r["type"] in ("json_ld", "page_state") for r in codes):
            return True
        query = parse_qs(urlsplit(url).query)
        product_ids = query.get("product_id", [])
        return (query.get("route") == ["product/product"] and len(product_ids) == 1
                and product_ids[0].isascii() and product_ids[0].isdigit()
                and any(r["how"] == _DETAIL_ITEM_NUMBER for r in codes))

    def own_code(url: str) -> str:  # last path or query token: /products/?led-profiles/1100
        parts = urlsplit(url)
        tok = re.split(r"[/=&?]", (parts.query or parts.path).rstrip("/"))[-1]
        return tok.lower() if len(tok) >= 3 else ""

    def looks_like_product(u: str, o: dict) -> bool:  # no machine id (static, JS-built pages)
        docs = [str(it["value"]).rsplit("/", 1)[-1].lower() for f in DOC_FIELDS
                for it in o.get(f, [])]
        code = own_code(u)
        # links documents named with its own code (LT_1100_IS.pdf on .../1100)
        if code and any(re.search(rf"(^|[^a-z0-9]){re.escape(code)}([^a-z0-9]|$)", d)
                        for d in docs):
            return True
        return bool(o.get("specs")) and bool(docs)

    confirmed = [u for u in pages if states_id(u, observed[u])]
    if not confirmed:
        confirmed = [u for u, page in pages.items()
                     if BeautifulSoup(page, "html.parser").select_one("body.woocommerce.single-product")]
    if not confirmed:
        confirmed = [u for u in pages if looks_like_product(u, observed[u])]
    marker = _url_marker(confirmed)
    kinds = {}
    for u, h in pages.items():
        if u in confirmed or (marker and marker in urlsplit(u).path):
            kinds[u] = "product"
        elif marker and len(re.findall(re.escape(marker), h)) >= 5:
            kinds[u] = "listing"
        else:
            kinds[u] = "other"
    return kinds, marker


_RANGE_HEADING = re.compile(r"\||\bseries\b|\bfamily\b|\brange\b|\(\w+/?\)|/\w+/", re.I)


def family_pages(pages: dict[str, str], observed: dict[str, dict]) -> dict[str, Any]:
    """Family pages in the sample and why: 2+ child parts listed on the page, or no single
    product id while the heading names a range/series. Their children come from the page,
    the family sheet's ordering table or its part-code grammar (families.py)."""
    found = {}
    for u in pages:
        o = observed[u]
        # one linked part is a related/alternative part (TE), not a family
        kids = [r for r in o.get("children", [])
                if int((re.match(r"\d+", str(r.get("value"))) or [0])[0]) >= 2]
        name = str((o.get("name") or [{}])[0].get("value", ""))
        has_id = any(r["type"] in ("json_ld", "page_state") for r in o.get("sku", []))
        if kids:
            found[u] = {"why": "children listed on page", "how": kids[0]["how"]}
        elif not has_id and _RANGE_HEADING.search(name):
            found[u] = {"why": "no single product id; heading names a range", "heading": name}
    return {"count": len(found), "of": len(pages), "examples": dict(list(found.items())[:5])}


def build_recipe(site: str, pages: dict[str, str], failures: dict[str, str]) -> dict[str, Any]:
    """Aggregate per-page observations into per-field routes with proof and examples.
    Fields are measured on product pages only; the rest is reported, not counted."""
    observed = {url: observe(page, url) for url, page in pages.items()}
    kinds, marker = classify_pages(pages, observed)
    not_products = {u: k for u, k in kinds.items() if k != "product"}
    pages = {u: h for u, h in pages.items() if kinds[u] == "product"}
    n = len(pages)
    per_field: dict[str, dict[tuple[str, str], dict[str, Any]]] = defaultdict(dict)
    sections: Counter = Counter()
    js_shell = 0
    # Site furniture: the same document on most pages (footer warranty, full catalog) is not
    # this product's document.
    doc_freq = Counter(v for u, o in observed.items() if u in pages for f in DOC_FIELDS
                       for v in {str(it["value"]) for it in o.get(f, [])})
    chrome = {u for u, k in doc_freq.items() if n >= 5 and k > 0.3 * n}
    for url, page in pages.items():
        js_shell += bool(_JS_SHELL.search(page))
        sections.update(set(_sections(page)))
        for field, items in observed[url].items():
            seen_routes = set()
            items = [it for it in items if str(it["value"]) not in chrome]
            for it in items:
                key = (it["type"], it["how"])
                r = per_field[field].setdefault(key, {"type": it["type"], "how": it["how"],
                                                      "hits": 0, "examples": [],
                                                      "labels": Counter(), "urls": [],
                                                      "values": Counter()})
                if key not in seen_routes:
                    r["hits"] += 1
                    r["values"][str(it.get("key", it["value"]))] += 1
                    seen_routes.add(key)
                    if len(r["examples"]) < 3:
                        r["examples"].append({"page": url, "value": str(it["value"])[:160]})
                if it.get("label"):
                    r["labels"][it["label"][:60]] += 1
                if field in DOC_FIELDS:
                    r["urls"].append(str(it["value"]))
    # an href folder shared by several document types (WordPress uploads/sites/2/) does not
    # tell one type from another: only a folder unique to one type becomes its route
    markers = {(f, k): mk for f in DOC_FIELDS for k, r in per_field.get(f, {}).items()
               if r["how"] == "a[href] document link" and (mk := _href_marker(r["urls"]))}
    shared = {mk for mk, c in Counter(markers.values()).items() if c > 1}
    fields: dict[str, Any] = {}
    furniture = []
    for field in FIELDS:
        routes = []
        for k, r in sorted(per_field.get(field, {}).items(), key=lambda kv: -kv[1]["hits"]):
            route = {"type": r["type"], "how": r["how"], "proof": f"{r['hits']}/{n}",
                     "status": "proven" if r["hits"] >= PROVEN * n else "partial",
                     "examples": r["examples"]}
            top, same = r["values"].most_common(1)[0]
            if field in PER_PRODUCT and n >= 5 and same >= FURNITURE * n:
                route["status"] = "site_furniture"
                route["why"] = f"same value on {same}/{n} products: {top[:80]}"
                furniture.append({"field": field, "how": r["how"], "value": top[:160]})
            if r["labels"]:
                route["label_variants"] = [lab for lab, _ in r["labels"].most_common(5)]
            if (mk := markers.get((field, k))) and mk not in shared:
                route["how"] = f'a[href*="{mk}"]'
            routes.append(route)
        routes.sort(key=lambda r: r["status"] == "site_furniture")
        best = max((int(r["proof"].split("/")[0]) for r in routes
                    if r["status"] != "site_furniture"), default=0)
        fields[field] = {
            "routes": routes,
            "coverage": f"{best}/{n}",
            "status": ("no_product_pages_in_sample" if not n else
                       "proven" if best >= PROVEN * n else "partial" if best else
                       "not_found_on_sample"),
            # written by the agent from a real walk-through (catalog-recon checklist)
            "browser_instructions": "",
            "verify": _VERIFY.get(field, "value present and belongs to this product"),
            "pitfalls": [],
            "not_available_when": "",
        }
    return {
        "site": site, "surveyed": date.today().isoformat(), "sample_size": n,
        "fetch_failures": failures,
        "product_url_marker": marker,
        "page_kinds": dict(Counter(kinds.values())),
        "not_product_pages": not_products,  # data quality: catalog rows pointing here
        "family_pages": family_pages(pages, observed),
        "page_type": "js_app_shell" if js_shell > n / 2 else "server_html",
        "document_sections_seen": [s for s, _ in sections.most_common(8)],
        "site_furniture_documents": sorted(chrome)[:10],
        "site_furniture_routes": furniture,
        "fields": fields,
        "rules": ["Never compose or guess a URL: every value comes from a listed route or the "
                  "browser instructions.",
                  "A route below 90% of the sample is partial: try the next route, then the "
                  "browser instructions, then record not_available_when."],
    }


_VERIFY = {
    "sku": "equals the code printed on the page heading or spec table, not a page id",
    "spec_sheet": "the PDF prints this product's code on a row with ratings "
                  "(spec_resolve matcher); a family sheet must list this code",
    "children": "every child code has its own row/page (family_explode)",
    "category": "the page breadcrumb, without Home/Products",
    "image": "a product photo URL, not a logo or placeholder",
}


async def _fetch_pages(urls: list[str], cache: Path, delay: float,
                       cache_only: bool = False) -> tuple[dict, dict]:
    """Pages from the engine page cache (where import_browser_pages.py puts browser
    captures), else over HTTP. `cache_only`: never request, a page not cached fails."""
    pages, failures = {}, {}
    async with httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True) as client:
        f = Fetcher(client, cache, delay=delay)
        async def fetch(u: str) -> None:
            if cache_only:
                path, meta = f._path(u, ".html"), f._path(u, ".meta.json")
                if not (path.exists() and meta.exists()):
                    failures[u] = "not in cache"
                    return
                status, body = json.loads(meta.read_text())["status"], path.read_bytes()
            else:
                status, body, _ = await f.get(u, suffix=".html")
            html = body.decode("utf-8", "replace") if body else ""
            if status != 200 or is_cloudflare_or_waf_html(html):
                failures[u] = f"HTTP {status}" if status != 200 else "bot screen"
                return
            pages[u] = html

        await asyncio.gather(*(fetch(u) for u in dict.fromkeys(urls)))
        pages = {u: pages[u] for u in urls if u in pages}
    return pages, failures


_ID_SEG = re.compile(r"\d{3,}|^[0-9a-f-]{8,}$", re.I)


def stratified(urls: list[str], k: int, seed: int = 0) -> list[str]:
    """Round-robin over URL parent directories, so the sample spans categories. Id-like
    segments are skipped (/products/detail/<id>/<brand>/ groups by brand); within a group
    the pick is seeded-random, not file order (a sorted file would give its first lines)."""
    dirs = {u: [p for p in urlsplit(u).path.rstrip("/").split("/")[:-1]
                if p and not _ID_SEG.search(p)] for u in dict.fromkeys(urls)}
    # the deepest level with at most 2k groups (/products/detail/<brand>, not
    # /<brand>/<series>: thousands of series would fill the sample from the first few)
    for depth in range(4, -1, -1):
        groups: dict[str, list[str]] = defaultdict(list)
        for u, path in dirs.items():
            groups["/".join(path[:depth])].append(u)
        if len(groups) <= 2 * max(k, 1):
            break
    rng = random.Random(seed)  # group order too: more groups than picks must not mean "a-c"
    groups = {g: rng.sample(groups[g], len(groups[g]))
              for g in rng.sample(sorted(groups), len(groups))}
    out: list[str] = []
    while len(out) < k and any(groups.values()):
        for g in list(groups):
            if groups[g] and len(out) < k:
                out.append(groups[g].pop(0))
    return out


async def survey(site: str, urls: list[str] | None, sample: int, cache: Path,
                 delay: float, render: int = 0, cache_only: bool = False) -> dict[str, Any]:
    if not urls:
        from .site_scrape import discover_product_urls
        found = await discover_product_urls(site)
        urls = found["urls"]
    picked = stratified(urls, sample)
    pages, failures = await _fetch_pages(picked, cache, delay, cache_only)
    recipe = build_recipe(site, pages, failures)
    marker, have = recipe["product_url_marker"], recipe["sample_size"]
    if marker and have < sample:  # top up with URLs shaped like proven product pages
        more = stratified([u for u in urls if marker in urlsplit(u).path and u not in pages
                           and u not in failures], sample - have)
        extra, extra_fail = await _fetch_pages(more, cache, delay, cache_only)
        not_products = recipe["not_product_pages"]
        pages = {**pages, **extra}
        recipe = build_recipe(site, pages, {**failures, **extra_fail})
        recipe["not_product_pages"] = {**not_products, **recipe["not_product_pages"]}
        picked += more
    recipe["sample_urls"] = picked
    if render:
        weak = any(f["status"] != "proven" for f in recipe["fields"].values())
        products = [u for u in pages if u not in recipe["not_product_pages"]][:render]
        if weak and products:
            add_rendered_routes(recipe, await render_pages(products), pages)
    return recipe


# Opens document/spec tabs and accordions, never consent, login, cart or quote controls.
EXPAND_JS = r"""async () => {
  const want = new RegExp("document|download|resource|literature|spec|technical|install|" +
    "manual|drawing|cad|certif|data ?sheet|part|ordering|model|variant|configur", "i");
  const avoid = new RegExp("cookie|consent|accept|reject|privacy|login|sign ?in|cart|buy|" +
    "quote|subscribe|newsletter|share|print|email", "i");
  const els = [...document.querySelectorAll('button,[role=tab],summary,[aria-expanded="false"]')]
    .filter(e => { const t = (e.innerText || e.getAttribute('aria-label') || '').trim();
                   return t && t.length < 50 && want.test(t) && !avoid.test(t); });
  const clicked = [];
  for (const e of els.slice(0, 8)) {
    try { e.click(); clicked.push((e.innerText || '').trim().slice(0, 40)); } catch (_) {}
  }
  if (clicked.length) await new Promise(r => requestAnimationFrame(r));
  return {clicked};
}"""


async def render_pages(urls: list[str], delay: float = 0.0) -> dict[str, tuple[str, list[str]]]:
    """Code-driven visible browser (Playwright MCP, no model tokens): render each page,
    open its document/spec tabs, return (rendered html, labels clicked)."""
    from .playwright_fetch import fallback_browser
    from .site_playbook import mcp_json
    out: dict[str, tuple[str, list[str]]] = {}
    async def render(u: str, index: int) -> None:
        if index and delay:
            await asyncio.sleep(index * delay)
        async with fallback_browser() as b:
            try:
                _, html = await b.fetch_html(u, wait_seconds=0)
                clicked: list[str] = []
                if getattr(b, "_session", None) is not None:
                    ev = await b._session.call_tool("browser_evaluate", {"function": EXPAND_JS})
                    data = {} if getattr(ev, "isError", False) else mcp_json(ev)
                    clicked = data.get("clicked", []) if isinstance(data, dict) else []
                    _, html = await b._read_page(u)
                if html and not is_cloudflare_or_waf_html(html):
                    out[u] = (html, clicked)
            except Exception:  # one page failing never stops the survey
                return
    await asyncio.gather(*(render(u, i) for i, u in enumerate(dict.fromkeys(urls))))
    return out


_CONSENT_UI = re.compile(r"\b(ot-|onetrust|cookie|consent|gdpr|cmp-)", re.I)


def add_rendered_routes(recipe: dict[str, Any], rendered: dict[str, tuple[str, list[str]]],
                        static: dict[str, str] | None = None) -> None:
    """Routes that appear only after rendering + expanding become `browser_css` routes.
    `adds_over_static`: pages where the plain fetch had no value for the field and the
    rendered page did: the number that says whether rendering is worth its cost."""
    static = static or {}
    for field, spec in recipe["fields"].items():
        if spec["status"] == "proven":
            continue
        known = {(r["type"], r["how"]) for r in spec["routes"]}
        found: dict[str, dict[str, Any]] = {}
        adds = 0
        for u, (html, clicked) in rendered.items():
            items = [it for it in observe(html, u).get(field, [])
                     if not _CONSENT_UI.search(it["how"])
                     and str(it["value"]) not in recipe["site_furniture_documents"]]
            had = bool(observe(static[u], u).get(field)) if u in static else True
            adds += bool(items) and not had
            seen = set()
            for it in items:
                if (it["type"], it["how"]) in known:
                    continue
                r = found.setdefault(it["how"], {"type": "browser_css", "how": it["how"],
                                                 "hits": 0, "examples": [], "clicked": Counter(),
                                                 "urls": []})
                if it["how"] not in seen:  # count pages, not links
                    seen.add(it["how"])
                    r["hits"] += 1
                    r["clicked"].update(clicked)
                    if len(r["examples"]) < 3:
                        r["examples"].append({"page": u, "value": str(it["value"])[:160]})
                r["urls"].append(str(it["value"]))
        for r in found.values():
            mk = _href_marker(r["urls"]) if field in DOC_FIELDS else ""
            spec["routes"].append({
                "type": "browser_css", "how": f'a[href*="{mk}"]' if mk else r["how"],
                "proof": f"{r['hits']}/{len(rendered)} rendered",
                "requires": "visible browser render" + (
                    "; open: " + ", ".join(f"'{c}'" for c, _ in r["clicked"].most_common(3))
                    if r["clicked"] else ""),
                "status": "proven" if r["hits"] >= PROVEN * len(rendered) else "partial",
                "examples": r["examples"]})
        spec["rendered_checked"] = len(rendered)
        spec["rendered_adds_over_static"] = f"{adds}/{len(rendered)}"
    recipe["rendered_sample"] = len(rendered)


def _selector_hit(soup: BeautifulSoup, how: str) -> bool:
    """A route written as CSS (`sel`, `sel@attr`, `sel (label, value)`) gives a value here.
    Prose routes are not selectors: they only count through the engine's own observation."""
    sel, _, attr = how.removesuffix(" (label, value)").partition("@")
    try:
        els = soup.select(sel)
    except Exception:  # prose, not a selector
        return False
    return any((el.get(attr) if attr else el.get_text(strip=True)) for el in els)


def apply_recipe(recipe: dict[str, Any], page_html: str, url: str) -> dict[str, str]:
    """Which fields the recipe's routes reach on one (unseen) page: route that worked.
    Each route is scored as written: the engine's own route names match its observation,
    CSS routes (hand-added ones included) are run against the page."""
    obs = observe(page_html, url)
    soup = _soup(page_html)
    got = {}
    for field, spec in recipe["fields"].items():
        seen = {(it["type"], it["how"]) for it in obs.get(field, [])}
        for r in spec["routes"]:
            if r.get("status") == "site_furniture":
                continue
            if (r["type"], r["how"]) in seen or (
                    r["type"] in ("css", "browser_css") and _selector_hit(soup, r["how"])):
                got[field] = f'{r["type"]}: {r["how"]}'
                break
    return got


async def check(recipe_path: Path, urls: list[str], cache: Path, delay: float,
                cache_only: bool = False) -> dict:
    recipe = json.loads(recipe_path.read_text())
    pages, failures = await _fetch_pages(urls, cache, delay, cache_only)
    score: Counter = Counter()
    for u, h in pages.items():
        score.update(apply_recipe(recipe, h, u).keys())
    n = len(pages)
    return {"checked": n, "fetch_failures": failures,
            "fields": {f: f"{score[f]}/{n}" for f in recipe["fields"]
                       if recipe["fields"][f]["routes"]}}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("survey")
    s.add_argument("--site", required=True)
    s.add_argument("--urls", help="file of product URLs (e.g. from the Catalog export)")
    s.add_argument("--sample", type=int, default=30)
    s.add_argument("--out", required=True, help="manufacturers/<slug>/03_survey/output")
    s.add_argument("--render", type=int, default=0, metavar="N",
                   help="render N sample products in the visible browser (no model tokens) "
                        "and add routes that only exist after rendering")
    c = sub.add_parser("check")
    c.add_argument("--recipe", required=True)
    c.add_argument("--urls", required=True)
    for p in (s, c):
        p.add_argument("--cache", default="runs/_cache/spec-resolve")
        p.add_argument("--delay", type=float, default=0.0)
        p.add_argument("--cache-only", action="store_true",
                       help="read pages only from --cache (browser captures imported with "
                            "_tools/import_browser_pages.py); never request a page")
    a = ap.parse_args(argv)
    urls = [u.strip() for u in Path(a.urls).read_text().split() if u.strip()] if a.urls else None
    if a.cmd == "survey":
        recipe = asyncio.run(survey(a.site, urls, a.sample, Path(a.cache), a.delay, a.render,
                                    a.cache_only))
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        path = out / f"{urlsplit(a.site).netloc or a.site}.json"
        path.write_text(json.dumps(recipe, indent=1, ensure_ascii=False))
        print(json.dumps({"recipe": str(path), "sample": recipe["sample_size"],
                          "page_type": recipe["page_type"],
                          "fields": {f: v["coverage"] + " " + v["status"]
                                     for f, v in recipe["fields"].items()}}, indent=1))
    else:
        print(json.dumps(asyncio.run(check(Path(a.recipe), urls or [], Path(a.cache),
                                           a.delay, a.cache_only)), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
