"""Resolve spec sheets for a list of products with deterministic, page-level evidence.

Input is a product list (SKU, factory part number, product URL). Output is, per product, a
PDF URL with the physical page that prints the exact code in a row carrying technical values,
or a reason and the next source to check. No model is called here: rows the rules cannot
decide become small decision packets, and the answers to those packets become rules
(`spec_rules.json`) so the next product of the same kind needs no model at all.

The ladder, cheapest first, per manufacturer:

1. Documents: literature/catalog pages linked from the manufacturer's home page (plus any
   saved in the rules), every PDF on them, indexed page by page.
2. Identity bridge: a public JSON endpoint (saved rule) that maps a model number to the
   catalog number printed in those documents. Only a record whose value equals the SKU
   exactly contributes keys.
3. URL templates learned from already-verified links whose URL embeds the SKU.

Matching rules (each learned from a false positive):

* a key must contain a digit and 4+ characters; description words never match;
* a key does not match inside a longer code (`64337` is not `64337-068`, `TAT-30` is
  not `TAT-30/1T`);
* index and table-of-contents pages never count;
* an exact row needs 3+ technical values once other catalog codes are removed;
* garbled text layers are flagged for a visual check, never silently trusted.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import quote, urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx

from .catalog_ops import _DEFAULT_HEADERS
from .domain_memory import is_cloudflare_or_waf_html

DEFAULT_CACHE = Path("runs/_cache/spec-resolve")
DEFAULT_RULES = Path("_shared/spec_rules.json")
MAX_PDF_BYTES = 40 * 1024 * 1024
MIN_TECH_VALUES = 3

# ---------------------------------------------------------------------------
# Pure rules
# ---------------------------------------------------------------------------

_ALNUM_RUN = re.compile(r"[A-Z0-9]+")


def norm(value: str | None) -> str:
    """Upper-case alphanumerics only: the prefilter form of a code."""
    return "".join(_ALNUM_RUN.findall((value or "").upper()))


def usable_key(key: str | None) -> bool:
    """A matchable code: 4+ alphanumerics including a digit. Words like 'GUARD' never match."""
    n = norm(key)
    return len(n) >= 4 and any(c.isdigit() for c in n)


@lru_cache(maxsize=65536)
def key_pattern(key: str) -> re.Pattern[str]:
    """Exact code, flexible internal separators, never inside a longer code."""
    runs = _ALNUM_RUN.findall(key.upper())
    body = r"[\s\-./]*".join(map(re.escape, runs))
    return re.compile(
        r"(?<![A-Z0-9])(?<![A-Z0-9][-/.])" + body + r"(?![A-Z0-9])(?![-/.][A-Z0-9])"
    )


_INDEX_COLUMNS = re.compile(
    r"\b(MODEL|CATALOG|PART|ITEM)S?(\s+(NO\.?|NUMBER|#))?\s+PAGE\b.{0,80}?"
    r"\b(MODEL|CATALOG|PART|ITEM)S?(\s+(NO\.?|NUMBER|#))?\s+PAGE\b"
)
_PAGE_REF_PAIR = re.compile(r"[A-Z0-9][A-Z0-9/.\-]{2,}\s+\d{1,3}(?:,\s*\d{1,3})*(?=\s|$)")


def is_index_page(text: str) -> bool:
    """Index / contents pages list every model with a page number and prove nothing."""
    upper = text.upper()
    head = upper[:800]
    if re.search(r"^\s*(INDEX|TABLE OF CONTENTS|CONTENTS)\s*$", head, re.M):
        return True
    if re.search(r"\b(PRODUCT|MODEL|PART|ALPHABETICAL|NUMERICAL)\s+INDEX\b|\bINDEX\s+LISTING\b",
                 head):
        return True
    if _INDEX_COLUMNS.search(upper):
        return True
    # Backstop only: dense product tables reach ~2.6 code/number pairs per line, indexes ~3.7.
    lines = [ln for ln in text.splitlines() if ln.strip()]
    pairs = len(_PAGE_REF_PAIR.findall(upper))
    return pairs >= 150 and pairs >= 3.2 * max(len(lines), 1)


def garbled_ratio(text: str) -> float:
    """Share of 1-2 letter alphabetic tokens: high when a font lost its glyph mapping."""
    words = re.findall(r"[A-Za-z]+", text)
    if len(words) < 30:
        return 0.0
    return sum(1 for w in words if len(w) <= 2) / len(words)


_OTHER_CODE = re.compile(
    r"(?<![A-Z0-9])(?:"
    r"\d{6,}[A-Z]?"  # catalog numbers: 03968102
    r"|\d{5}-\d{3}"  # part numbers: 64337-068
    r"|[A-Z]+\d[A-Z0-9]*(?:[-/][A-Z0-9]+)+"  # G1G5107CA1-L, HF684-TC
    r"|[A-Z]{1,5}[ -]?\d+[A-Z0-9.]*(?:-[A-Z0-9]+)+"  # spaced models: UHP 24-P, PB 36-B-HL
    r")(?![A-Z0-9])"
)
_TECH_VALUE = re.compile(
    r"(?<![A-Z0-9])\d[\d,]*(?:\.\d+)?"
    r"(?:\s*(?:”|\"|KW|W|V|VAC|A|AMP|HP|CFM|RPM|LBS?|MM|IN)(?![A-Z0-9]))?"
)


def _prints_longer_code(line: str, sku: str) -> bool:
    """The row prints a longer code that starts with the SKU (64337 -> 64337-017)."""
    runs = _ALNUM_RUN.findall(sku.upper())
    if not runs:
        return False
    body = r"[\s\-./]*".join(map(re.escape, runs))
    return bool(re.search(r"(?<![A-Z0-9])" + body + r"[-/.]?[A-Z0-9]", line.upper()))


def _count_other_codes(line: str, keys: Iterable[str]) -> int:
    s = line.upper()
    for k in keys:
        s = key_pattern(k).sub(" ", s)
    return len(_OTHER_CODE.findall(s))


def tech_values(line: str, keys: Iterable[str]) -> list[str]:
    """Numeric values left on a line once its own keys and every other catalog code are gone."""
    s = line.upper()
    for k in keys:
        s = key_pattern(k).sub(" ", s)
    s = _OTHER_CODE.sub(" ", s)
    return _TECH_VALUE.findall(s)


@dataclass
class PageHit:
    kind: str  # exact_row | mention
    url: str
    page: int
    key: str
    line: str
    values: list[str]
    flags: list[str] = field(default_factory=list)
    score: int = 0


@dataclass
class IndexedPage:
    url: str
    page: int
    upper: str
    flat: str
    is_index: bool
    garbled: bool
    ocr: bool = False


OCR_MARK = "\x00OCR\n"  # pdf_pages prefixes text it had to OCR


def index_page(text: str, url: str, page: int) -> IndexedPage:
    ocr = text.startswith(OCR_MARK)
    text = text.removeprefix(OCR_MARK)
    upper = text.upper()
    return IndexedPage(url, page, upper, norm(upper), is_index_page(text),
                       garbled_ratio(text) > 0.45, ocr)


def match_page(text: str, keys: list[str], sku: str, url: str, page: int) -> PageHit | None:
    """Best hit for any key on one page; None when the page is an index or has no match."""
    return match_indexed(index_page(text, url, page), keys, sku)


def match_indexed(p: IndexedPage, keys: list[str], sku: str) -> PageHit | None:
    if p.is_index:
        return None
    upper, flat, url, page = p.upper, p.flat, p.url, p.page
    best: PageHit | None = None
    for key in keys:
        if norm(key) not in flat:
            continue
        for m in key_pattern(key).finditer(upper):
            start = upper.rfind("\n", 0, m.start()) + 1
            end = upper.find("\n", m.end())
            line = _own_segment(upper[start : end if end != -1 else len(upper)], m.start() - start)
            values = [] if _DOT_LEADER.search(line) else tech_values(line, keys)
            others = _count_other_codes(line, keys)
            # A row of other part numbers with a few weights is a kit or a parts list.
            # More words than values is a sentence (a footnote), not a ratings row.
            words = len(_WORD.findall(line))
            kind = "exact_row" if len(values) >= MIN_TECH_VALUES and len(values) > others \
                and len(values) > words else "mention"
            if kind == "exact_row" and p.ocr and (others or _ocr_row_is_weak(line, key)):
                kind = "mention"  # OCR/vision text: a line naming several parts is a list a
                # reader assembled (or a garbled merge), not one printed row
            if kind == "exact_row" and key != sku and _prints_longer_code(line, sku):
                kind = "mention"  # bridge says 64337, the row says 64337-017: a conflict
            score = (100 if kind == "exact_row" else 0) + len(values) + (5 if key == sku else 0)
            if best is None or score > best.score:
                best = PageHit(kind, url, page, key, re.sub(r"\s+", " ", line).strip()[:240],
                               values, score=score)
    if best and p.garbled:
        best.flags.append("pdf_text_layer_garbled_check_visually")
    if best and p.ocr:
        best.flags.append("ocr_text_check_visually")
    return best


_MEASURED = re.compile(r"\d[.,]\d|\d\s*(?:MM|IN|V|A|W|AWG|KG|G|LB|°|C\b|%)")


def _ocr_row_is_weak(line: str, key: str) -> bool:
    """OCR/vision rows need more than the strict text-layer test: no sibling code of the
    same shape on the line (85196-1 | 85196-2 is a parts list), and at least one measured
    value (decimal or unit), so item/qty/rev integers alone never verify a part."""
    shape = _shape(key.upper())
    siblings = [t for t in _TOKEN.findall(key_pattern(key).sub(" ", line.upper()))
                if _shape(t) == shape]
    return bool(siblings) or not _MEASURED.search(line.upper())


_WORD = re.compile(r"\b[A-Z]{4,}\b")
_DOT_LEADER = re.compile(r"\.{5,}")  # "A8110 ....... 74": an index line, its numbers are pages
_TOKEN = re.compile(r"[A-Z0-9][A-Z0-9\-/.]*")


def _shape(token: str) -> str:
    return re.sub(r"[A-Z]", "A", re.sub(r"\d", "9", token))


def _own_segment(line: str, at: int) -> str:
    """The part of a line that belongs to the code at `at`.

    Catalogs print two or three products side by side. When the line starts with a code of the
    same shape (code-first layout), each code's cells run up to the next such code, so the
    neighbours' values must not count for this one. Other layouts keep the whole line.
    """
    m = _TOKEN.match(line, at)
    first = _TOKEN.search(line)
    if not m or not first:
        return line
    shape = _shape(m.group())
    if _shape(first.group()) != shape:
        return line
    for t in _TOKEN.finditer(line, m.end()):
        if t.group() != m.group() and _shape(t.group()) == shape:
            return line[at : t.start()]
    return line[at:]


_CODE_LIKE = re.compile(r"[A-Z0-9][A-Z0-9 .\-/]{3,40}")
_ID_FIELD = re.compile(r"pcn|catalog|sku|part|model|number|num\b|upc|gtin|ean|code|item|stock",
                       re.IGNORECASE)
_NOT_ID_FIELD = re.compile(r"name|title|desc|display|table|tab|image|url|path|categor|family|"
                           r"series|product$|group|section", re.IGNORECASE)


def _is_id_field(key: str) -> bool:
    return bool(_ID_FIELD.search(key)) and not _NOT_ID_FIELD.search(key)


def bridge_keys(payload: Any, sku: str) -> list[str]:
    """Catalog numbers that a JSON record ties one-to-one to this exact SKU.

    A record (dict) counts only when one of its identifier fields equals the SKU. Its other
    identifier fields (pcn, catalog, part, model, upc...) holding a code become extra keys.
    Never a name, table or family field: a replacement part's record names the model it fits
    in `table`, and 'fits model X' is not 'is model X'. A field that yields more than one
    value across records is ambiguous (a part listed under many models) and is dropped.
    """
    want = norm(sku)
    by_field: dict[str, set[str]] = defaultdict(set)

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            ids = {k: v.strip() for k, v in node.items()
                   if isinstance(k, str) and isinstance(v, str) and v.strip() and _is_id_field(k)}
            if any(norm(v) == want for v in ids.values()):
                for k, v in ids.items():
                    if norm(v) != want and "/" not in v and _CODE_LIKE.fullmatch(v.upper()) \
                            and usable_key(v):
                        by_field[k].add(v)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(payload)
    return [next(iter(vals)) for _, vals in sorted(by_field.items()) if len(vals) == 1]


def learn_url_templates(
    rows: Iterable[dict[str, str]], min_support: int = 3
) -> dict[str, list[str]]:
    """Per manufacturer, URL templates with the SKU embedded, seen on min_support verified links."""
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for r in rows:
        sku, url = (r.get("sku") or "").strip(), (r.get("spec_sheet_url") or "").split("#")[0]
        if not usable_key(sku) or not url:
            continue
        path_start = url.find("/", url.find("//") + 2)
        for form in dict.fromkeys([sku, quote(sku), sku.replace(" ", "")]):
            i = url.upper().find(form.upper(), max(path_start, 0))
            if path_start > 0 and i > path_start:
                counts[r.get("manufacturer", "")][url[:i] + "{sku}" + url[i + len(form):]] += 1
                break
    return {
        m: [t for t, n in c.most_common() if n >= min_support]
        for m, c in counts.items()
        if any(n >= min_support for n in c.values())
    }


_LIT_RE = re.compile(
    r"catalog|literature|download|resource|submittal|spec|brochure|flyer|document|library|"
    r"technical|data.?sheet",
    re.IGNORECASE,
)
_PDF_SKIP = re.compile(
    r"warrant|install|manual|instruction|oipm|owner|rohs|sds|msds|safety|terms|credit|"
    r"application|w-?9|return|pric(e|ing)|map-|"
    r"policy|careers|press",
    re.IGNORECASE,
)
_ANCHOR = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.IGNORECASE | re.S)
_HREF_ATTR = re.compile(r"href=[\"']([^\"'#]+)[\"']", re.IGNORECASE)
_TITLE_ATTR = re.compile(r"(?:title|aria-label)=[\"']([^\"']+)[\"']", re.IGNORECASE)
_DOC_RANK = re.compile(r"catalog|submittal|spec|data|price|selection", re.IGNORECASE)


def registrable(host: str) -> str:
    parts = (host or "").lower().strip(".").split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host.lower()


def page_links(html: str, base: str) -> tuple[list[str], list[str]]:
    """(literature pages on the same registrable domain, PDF links) found in one HTML page."""
    lit, labeled = labeled_links(html, base)
    return lit, [u for u, _ in labeled]


def labeled_links(html: str, base: str) -> tuple[list[str], list[tuple[str, str]]]:
    """Literature pages, and PDF links with their label (text + title attribute)."""
    lit, pdfs = [], []
    site = registrable(urlsplit(base).hostname or "")
    for attrs, text in _ANCHOR.findall(html or ""):
        m = _HREF_ATTR.search(attrs)
        if not m:
            continue
        link = urljoin(base, m.group(1).strip())
        title = _TITLE_ATTR.search(attrs)
        label = re.sub(r"<[^>]+>", " ", text) + " " + (title.group(1) if title else "")
        path = urlsplit(link).path.lower()
        if path.endswith(".pdf") or ".pdf?" in link.lower():
            if not _PDF_SKIP.search(path.rsplit("/", 1)[-1] + " " + label):
                pdfs.append((link, re.sub(r"\s+", " ", label).strip()))
        elif registrable(urlsplit(link).hostname or "") == site and (
            _LIT_RE.search(path) or _LIT_RE.search(label)
        ):
            lit.append(link.split("?")[0])
    return list(dict.fromkeys(lit)), list(dict.fromkeys(pdfs))


_SCRIPT_SRC = re.compile(r"<script[^>]+src=[\"']([^\"']+\.js[^\"']*)[\"']", re.IGNORECASE)
_API_LITERAL = re.compile(r"[\"'`](/api/[A-Za-z0-9_\-/.]{2,80})[\"'`]")
_API_TEMPLATE = re.compile(r"`([^`]{0,60}/[A-Za-z]+[A-Za-z0-9_]*\?[^`]{0,120}\$\{[^`]{0,120})`")
_API_FETCH = re.compile(r"fetch\(\s*[`\"']([^`\"']{4,160})[`\"']")


def bundle_api_candidates(js: str) -> dict[str, list[str]]:
    """Observations only: API base paths and request templates printed in a JS bundle."""
    return {
        "base_paths": sorted(set(_API_LITERAL.findall(js)))[:40],
        "templates": sorted(set(_API_TEMPLATE.findall(js)))[:40],
        "fetch_targets": sorted(set(_API_FETCH.findall(js)))[:40],
    }


_PLACEHOLDER_SKU = re.compile(r"^(SKU|P|PROD|PRODUCT|ITEM|TEST)[-_ ]?\d{1,6}$", re.IGNORECASE)


def placeholder_reason(row: dict[str, str]) -> str | None:
    """Rows that can never yield a sheet: fabricated or category-level identities."""
    url = (row.get("product_url") or "").lower()
    sku = (row.get("sku") or "").strip()
    if re.search(r"(^|//|\.)example\.(com|org|net)\b", url):
        return "fabricated_example_domain_url"
    if (row.get("catalog_review_status") or "") == "review_before_spec_search":
        return "catalog_review: " + (row.get("catalog_review_reason") or "")[:80]
    if _PLACEHOLDER_SKU.match(sku) or re.fullmatch(r"\d{5}[A-Z]{2}", sku):
        return "placeholder_sku"
    if not usable_key(sku) and not usable_key(row.get("factory_part_number")):
        return "no_usable_code"
    return None


# ---------------------------------------------------------------------------
# Network + documents
# ---------------------------------------------------------------------------


TEMPLATE_MIN_TRIES, TEMPLATE_MIN_RATE = 40, 0.05


def _template_dead(tries: int, found: int) -> bool:
    """A learned URL pattern that has stopped paying: after 40 guesses, under 5% of them
    returned a document. Each miss costs a polite delay; 8 dead Hubbell patterns cost ~6 h."""
    return tries >= TEMPLATE_MIN_TRIES and found / tries < TEMPLATE_MIN_RATE


def pdf_pages(path: Path, vision_dir: Path | None = None, sha: str = "") -> list[str]:
    """Physical pages of a PDF (blank pages kept) from one `pdftotext -layout` call.

    Image-only pages, best reader first: Mistral OCR (`MISTRAL_API_KEY`) -> a vision model
    (page PNG queued in `vision_dir` for the harness to transcribe; the transcript replaces
    the page on the next load, see `apply_vision`) -> tesseract, the last resort, kept only
    until a transcript arrives."""
    if not shutil.which("pdftotext"):
        raise RuntimeError("pdftotext (Poppler) is required: brew install poppler")
    out = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=300
    ).stdout
    pages = out.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    blank = [i for i, t in enumerate(pages) if len(t.strip()) < 30]
    if blank and len(blank) <= MAX_OCR_PAGES and os.environ.get("MISTRAL_API_KEY"):
        ocr = _mistral_ocr(path, blank)  # paid, much better on drawings and tables
        for i in blank:
            if ocr.get(i, "").strip():
                pages[i] = OCR_MARK + ocr[i]
        blank = [i for i in blank if not pages[i].startswith(OCR_MARK)]
    if blank and len(blank) <= MAX_OCR_PAGES and vision_dir and sha and shutil.which(
            "pdftoppm"):
        vision_dir.mkdir(parents=True, exist_ok=True)
        for i in blank:
            subprocess.run(["pdftoppm", "-r", "150", "-png", "-singlefile", "-f", str(i + 1),
                            "-l", str(i + 1), str(path), str(vision_dir / f"{sha}-p{i + 1}")],
                           capture_output=True, timeout=120)
    if blank and len(blank) <= MAX_OCR_PAGES and shutil.which("tesseract") and shutil.which(
            "pdftoppm"):
        for i in blank:  # image-only page (scanned drawing): OCR it, and say so
            text = _ocr_page(path, i + 1)
            if text.strip():
                pages[i] = OCR_MARK + text
    return pages


MAX_OCR_PAGES = 12  # a scanned 300-page catalog is not OCR'd page by page here


def _mistral_ocr(path: Path, page_indexes: list[int]) -> dict[int, str]:
    """Mistral Document AI OCR (`MISTRAL_API_KEY`, model `MISTRAL_OCR_MODEL` or
    mistral-ocr-latest) for the given 0-based pages. Tables come back as markdown rows, one
    line each, which is what the row matcher needs. Any failure -> {} (tesseract next)."""
    import base64

    import httpx
    body = {"model": os.environ.get("MISTRAL_OCR_MODEL", "mistral-ocr-latest"),
            "document": {"type": "document_url", "document_url":
                         "data:application/pdf;base64," + base64.b64encode(
                             path.read_bytes()).decode()},
            "pages": page_indexes}
    try:
        r = httpx.post("https://api.mistral.ai/v1/ocr", json=body, timeout=180,
                       headers={"Authorization": f"Bearer {os.environ['MISTRAL_API_KEY']}"})
        r.raise_for_status()
        return {pg["index"]: pg.get("markdown", "") for pg in r.json().get("pages", [])}
    except (httpx.HTTPError, ValueError, KeyError):
        return {}


def title_block_match(url: str, code: str, pages: list[IndexedPage]) -> bool:
    """A drawing made for exactly this part: the document's own number (file name or
    DocNm/DocumentID parameter) IS the part code, and the code is printed on it. Counts as
    verified with method `drawing_title_block_match` (no spec row: say so)."""
    from urllib.parse import parse_qs, urlsplit
    u = urlsplit(url)
    q = parse_qs(u.query)
    names = [*(q.get("DocNm") or []), *(q.get("DocumentID") or []),
             u.path.rsplit("/", 1)[-1].rsplit(".", 1)[0]]
    want = norm(code.upper())
    return bool(want) and any(norm(n.upper()) == want for n in names) and any(
        want in pg.flat for pg in pages)


VISION_MARK = "\x00OCR\nvision\n"


def apply_vision(pages: list[str], vision_dir: Path, sha: str) -> list[str]:
    """Swap in vision-model transcripts (`<sha>-p<N>.txt`) for their pages; the page image
    is deleted once transcribed (keep evidence, not files)."""
    out = list(pages)
    for i in range(len(out)):
        txt = vision_dir / f"{sha}-p{i + 1}.txt"
        if not txt.exists():  # readers sometimes keep the image suffix: x.png.txt
            txt = vision_dir / f"{sha}-p{i + 1}.png.txt"
        if txt.exists() and txt.read_text().strip():
            out[i] = VISION_MARK + txt.read_text()
            (vision_dir / f"{sha}-p{i + 1}.png").unlink(missing_ok=True)
    return out


def _ocr_page(path: Path, page: int) -> str:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "300", "-gray", "-png", "-f", str(page), "-l",
                        str(page), str(path), f"{tmp}/p"], capture_output=True, timeout=120)
        imgs = sorted(Path(tmp).glob("p*.png"))
        if not imgs:
            return ""
        return subprocess.run(["tesseract", str(imgs[0]), "-", "--psm", "6"],
                              capture_output=True, text=True, timeout=180).stdout


def _retry_after(value: str | None, default: float = 30.0, cap: float = 300.0) -> float:
    try:
        return min(max(float(value or default), 1.0), cap)
    except ValueError:  # an HTTP date: use the default rather than parse it
        return default


_BOT_SCREEN = re.compile(rb"<title>[^<]{0,40}(access denied|just a moment|attention required|"
                         rb"are you a robot|request unsuccessful)", re.I)


@dataclass
class Fetcher:
    client: httpx.AsyncClient
    cache: Path
    delay: float = 1.0
    requests: int = 0
    bytes: int = 0
    blocked: Counter = field(default_factory=Counter)
    browser: Any = None  # entered PlaywrightHtmlFetcher: retries pages a host refused to plain HTTP
    _last: dict[str, float] = field(default_factory=dict)
    _robots: dict[str, RobotFileParser | None] = field(default_factory=dict)

    async def _allowed(self, url: str) -> bool:
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self._robots:
            rp: RobotFileParser | None = RobotFileParser()
            try:
                r = await self.client.get(origin + "/robots.txt", timeout=20)
                self.requests += 1
                if r.status_code in (401, 403):
                    rp = None  # robots itself refused: treat the host as reachable-unknown
                else:
                    rp.parse(r.text.splitlines() if r.is_success else [])
            except httpx.HTTPError:
                rp = None
            self._robots[origin] = rp
        rp = self._robots[origin]
        return rp is None or rp.can_fetch("*", url)

    async def _wait(self, host: str) -> None:
        gap = self.delay - (time.monotonic() - self._last.get(host, 0.0))
        if gap > 0:
            await asyncio.sleep(gap)
        self._last[host] = time.monotonic()

    def _path(self, url: str, suffix: str) -> Path:
        return self.cache / (hashlib.sha256(url.encode()).hexdigest()[:24] + suffix)

    async def get(self, url: str, *, suffix: str = ".bin", max_bytes: int = MAX_PDF_BYTES
                  ) -> tuple[int, bytes, str]:
        """(status, body, content-type), cached on disk by URL; status 0 = not fetched."""
        path, meta = self._path(url, suffix), self._path(url, ".meta.json")
        if path.exists() and meta.exists():
            m = json.loads(meta.read_text())
            return m["status"], path.read_bytes(), m.get("type", "")
        if meta.exists() and json.loads(meta.read_text()).get("too_large"):
            self.blocked["too_large_remembered"] += 1  # never download it again
            return 0, b"", ""
        if not await self._allowed(url):
            self.blocked["robots"] += 1
            return 0, b"", ""
        await self._wait(urlsplit(url).netloc)
        try:
            r, body = await self._capped_get(url, max_bytes)
            if r.status_code == 429:  # the site asked us to slow down: wait as told, retry once
                self.blocked["429_waited"] += 1
                await asyncio.sleep(_retry_after(r.headers.get("retry-after")))
                r, body = await self._capped_get(url, max_bytes)
        except httpx.HTTPError as exc:
            self.blocked[type(exc).__name__] += 1
            return await self._via_browser(url, suffix)
        self.requests += 1
        self.bytes += len(body or b"")
        if body is None:  # over the cap: stopped reading, remembered so it is never refetched
            self.blocked["too_large"] += 1
            self.cache.mkdir(parents=True, exist_ok=True)
            meta.write_text(json.dumps({"url": str(r.url), "status": 0, "too_large": True}))
            return 0, b"", ""
        if r.status_code in (401, 403) or (suffix == ".html" and _BOT_SCREEN.search(body[:20000])):
            self.blocked[str(r.status_code)] += 1
            got = await self._via_browser(url, suffix)
            return got if got[0] else (r.status_code, b"", "")
        if r.status_code == 429 or r.status_code >= 500:
            self.blocked[str(r.status_code)] += 1
            return r.status_code, b"", ""  # never cache refusals: they can clear
        return self._store(url, suffix, str(r.url), r.status_code, body,
                           r.headers.get("content-type", ""))

    async def _capped_get(self, url: str, max_bytes: int) -> tuple[httpx.Response, bytes | None]:
        """Stream the body and stop at max_bytes (body None): a 300 MB brand catalog costs
        at most max_bytes once, not its full size on every product that links it."""
        async with self.client.stream("GET", url, timeout=120) as r:
            if int(r.headers.get("content-length") or 0) > max_bytes:
                return r, None
            chunks, size = [], 0
            async for chunk in r.aiter_bytes():
                size += len(chunk)
                if size > max_bytes:
                    return r, None
                chunks.append(chunk)
            return r, b"".join(chunks)

    def _store(self, url: str, suffix: str, final: str, status: int, body: bytes,
               ctype: str) -> tuple[int, bytes, str]:
        self.cache.mkdir(parents=True, exist_ok=True)
        self._path(url, suffix).write_bytes(body)
        self._path(url, ".meta.json").write_text(
            json.dumps({"url": final, "status": status, "type": ctype}))
        return status, body, ctype

    async def _via_browser(self, url: str, suffix: str) -> tuple[int, bytes, str]:
        """Pages only (product/literature HTML): robots and per-host delay were already applied.
        A refused PDF stays refused; its page's links still feed the ladder."""
        if self.browser is None or suffix != ".html":
            return 0, b"", ""
        try:
            final, html = await self.browser.fetch_html(url, wait_seconds=3.0)
        except Exception as exc:  # browser failures are a block, not a crash
            self.blocked["browser_" + type(exc).__name__] += 1
            return 0, b"", ""
        body = html.encode()
        if not html or _BOT_SCREEN.search(body[:20000]) or is_cloudflare_or_waf_html(html):
            self.blocked["browser_refused"] += 1
            return 0, b"", ""
        self.blocked["browser_fallback_ok"] += 1
        return self._store(url, suffix, final, 200, body, "text/html")


@dataclass
class Document:
    url: str
    sha256: str
    pages: list[IndexedPage]
    source: str


async def load_document(f: Fetcher, url: str, source: str) -> Document | None:
    """A PDF's page text. Only the text and the PDF's sha256 are kept; the PDF itself is
    deleted after extraction (retain URLs and evidence, not files) and refetched on demand."""
    kept = f._path(url, ".pages.json")
    if kept.exists():
        data = json.loads(kept.read_text())
    else:
        status, body, _ = await f.get(url, suffix=".pdf")
        if status != 200 or not body.startswith(b"%PDF-"):
            return None
        path = f._path(url, ".pdf")
        sha = hashlib.sha256(body).hexdigest()
        data = {"sha256": sha, "pages": pdf_pages(path, f.cache / "vision", sha)}
        kept.write_text(json.dumps(data))
        path.unlink(missing_ok=True)
    texts = apply_vision(data["pages"], f.cache / "vision", data["sha256"])
    pages = [index_page(t, url, i) for i, t in enumerate(texts, start=1)]
    return Document(url, data["sha256"], pages, source)


async def discover_sources(f: Fetcher, origins: list[str], *, max_lit: int = 12,
                           max_pdfs: int = 30) -> dict[str, Any]:
    """Home page -> literature pages -> PDFs, plus API candidates from the home page's JS."""
    lit_seen: list[str] = []
    pdfs: list[tuple[str, str]] = []
    api: dict[str, list[str]] = {"base_paths": [], "templates": [], "fetch_targets": []}
    queue = list(dict.fromkeys(origins))
    visited: set[str] = set()
    while queue and len(visited) < max_lit + len(origins):
        page = queue.pop(0)
        if page in visited:
            continue
        visited.add(page)
        status, body, ctype = await f.get(page, suffix=".html", max_bytes=5_000_000)
        if status != 200 or "html" not in (ctype or "html"):
            continue
        html = body.decode("utf-8", "ignore")
        lit, found = labeled_links(html, page)
        pdfs += found
        if page in origins:
            lit_seen += lit
            queue += lit[:max_lit]
            for src in _SCRIPT_SRC.findall(html)[:3]:
                js_url = urljoin(page, src)
                if registrable(urlsplit(js_url).hostname or "") != registrable(
                        urlsplit(page).hostname or ""):
                    continue
                s, js, _ = await f.get(js_url, suffix=".js", max_bytes=5_000_000)
                if s == 200:
                    for k, v in bundle_api_candidates(js.decode("utf-8", "ignore")).items():
                        api[k] = sorted(set(api[k]) | set(v))[:40]
    # Rank by what the link says it is: a catalog's name is often only in its title attribute.
    labels: dict[str, str] = {}
    for u, label in pdfs:
        labels[u] = (labels.get(u, "") + " " + label).strip()
    ranked = sorted(labels, key=lambda u: (
        not _DOC_RANK.search(u.rsplit("/", 1)[-1] + " " + labels[u]), u))
    return {"literature_pages": list(dict.fromkeys(lit_seen)), "pdfs": ranked[:max_pdfs],
            "api_candidates": api}


# ---------------------------------------------------------------------------
# Batch resolution
# ---------------------------------------------------------------------------

VERIFIED_FIELDS = ["product_id", "manufacturer_id", "manufacturer", "sku", "spec_sheet_url",
                   "evidence_url", "pdf_page", "verification_method", "evidence", "issue_flag",
                   "pdf_sha256"]
UNRESOLVED_FIELDS = ["product_id", "manufacturer_id", "manufacturer", "sku", "reason",
                     "next_source"]


def load_rules(path: Path) -> dict[str, dict[str, Any]]:
    return json.loads(path.read_text()) if path.exists() else {}


def save_rules(path: Path, rules: dict[str, dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rules, indent=2, sort_keys=True) + "\n")


def product_origins(rows: list[dict[str, str]], rule: dict[str, Any]) -> list[str]:
    if rule.get("origins"):
        return list(rule["origins"])
    hosts = Counter(urlsplit(r.get("product_url") or "").hostname for r in rows)
    hosts.pop(None, None)
    hosts.pop("", None)
    out = []
    for host, _ in hosts.most_common(2):
        if re.search(r"example\.(com|org|net)$", host):
            continue
        out += [f"https://www.{registrable(host)}/", f"https://{host}/"]
    return list(dict.fromkeys(out))


async def resolve_manufacturer(
    f: Fetcher, manufacturer: str, rows: list[dict[str, str]], rule: dict[str, Any],
    *, discover: bool, max_pdfs: int, log: Any,
) -> tuple[list[dict], list[dict], list[dict], dict[str, Any]]:
    verified, unresolved, packets = [], [], []
    stats: Counter[str] = Counter()
    learned: dict[str, Any] = {}
    live = []
    for r in rows:
        why = placeholder_reason(r)
        if why == "no_usable_code" and rule.get("identity_api") and (r.get("sku") or "").strip():
            why = None  # too short to match text, but the bridge can map it to a catalog number
        if why:
            unresolved.append(_unresolved(r, why, "catalog cleanup / delist"))
            stats["placeholder"] += 1
        else:
            live.append(r)
    if not live:
        return verified, unresolved, packets, {"stats": stats, "learned": learned}

    # 1. documents
    pdf_urls = list(rule.get("pdfs", []))
    if discover and rule.get("discover", True):
        origins = product_origins(live, rule) + list(rule.get("literature_pages", []))
        found = await discover_sources(f, origins, max_pdfs=max_pdfs)
        pdf_urls += found["pdfs"]
        learned["discovery"] = found
        if not found["pdfs"] and any(found["api_candidates"].values()):
            packets.append({"type": "source_discovery", "manufacturer": manufacturer,
                            "origins": origins, "api_candidates": found["api_candidates"],
                            "ask": "Pick an identity_api URL template with {sku}, or literature "
                                   "page URLs, and save them in spec_rules.json."})
    docs: list[Document] = []
    for url in list(dict.fromkeys(pdf_urls))[:max_pdfs]:
        doc = await load_document(f, url, "literature")
        if doc:
            docs.append(doc)
    stats["documents"] = len(docs)
    stats["pages_indexed"] = sum(len(d.pages) for d in docs)
    log(f"  {manufacturer}: {len(live)} products, {len(docs)} PDFs, "
        f"{stats['pages_indexed']} pages")

    # 2. identity bridge
    api = (rule.get("identity_api") or {}).get("url")
    hits_by_doc: Counter[str] = Counter()
    tmpl_tries: Counter[str] = Counter()  # per URL template: guesses and found documents
    tmpl_found: Counter[str] = Counter()
    for done, r in enumerate(live):
        if done and done % 100 == 0:  # a long manufacturer never looks frozen
            log(f"    {manufacturer}: {done}/{len(live)} products, "
                f"{len(verified)} verified so far")
        sku = r["sku"].strip()
        keys = [k for k in dict.fromkeys([sku, (r.get("factory_part_number") or "").strip()])
                if usable_key(k)]
        keys += [p + k for p in rule.get("key_prefixes", []) for k in list(keys)]
        if api and sku:
            status, body, _ = await f.get(api.format(sku=quote(sku, safe="")), suffix=".json",
                                          max_bytes=5_000_000)
            if status == 200:
                try:
                    bridged = bridge_keys(json.loads(body), sku)
                except ValueError:
                    bridged = []
                if bridged:
                    stats["bridged"] += 1
                keys += [k for k in bridged if k not in keys]
        best: PageHit | None = None
        sha = ""
        for d in docs:
            for pg in d.pages:
                hit = match_indexed(pg, keys, sku)
                if hit and (best is None or hit.score > best.score):
                    best, sha = hit, d.sha256
        if best and best.kind == "exact_row":
            hits_by_doc[best.url] += 1
            verified.append(_verified(r, best, sha, "manufacturer_document_exact_row" + (
                "_via_identity_bridge" if best.key not in (sku, r.get("factory_part_number"))
                else ""), rule))
            stats["verified_documents"] += 1
            continue
        # 3. the product's own page, then learned URL templates
        candidates: list[tuple[str, str]] = []
        page_url = (r.get("product_url") or "").strip()
        if rule.get("product_pages", True) and page_url.startswith("http"):
            status, body, _ = await f.get(page_url, suffix=".html")
            stats["product_page_requests"] += 1
            if status == 200:
                html = body.decode("utf-8", "replace")
                candidates += [(u, "product_page_link_exact_code")
                               for u in product_page_pdfs(html, page_url, keys)[:5]]
                for u, code in page_id_sheets(html, page_url, sku)[:2]:
                    keys = [*keys, code]  # page id -> sheet name -> catalog number
                    candidates.append((u, "product_page_id_sheet_exact_code"))
        tmpl_of: dict[str, str] = {}
        if usable_key(sku):
            live_tmpls = [t for t in rule.get("url_templates", []) if not _template_dead(
                tmpl_tries[t], tmpl_found[t])]
            stats["template_skipped_dead"] += len(rule.get("url_templates", [])) - len(live_tmpls)
            for t in sorted(live_tmpls, key=lambda t: -tmpl_found[t]):  # best pattern first
                u = t.replace("{sku}", quote(sku, safe="-_."))
                tmpl_of[u] = t
                candidates.append((u, "learned_url_template_exact_code"))
        tmpl_hit, tmpl_method = None, ""
        for url, method in dict.fromkeys(candidates):
            doc = await load_document(f, url, method)
            stats["template_requests"] += 1
            if url in tmpl_of:
                tmpl_tries[tmpl_of[url]] += 1
                tmpl_found[tmpl_of[url]] += bool(doc)
            if not doc:
                continue
            for pg in doc.pages[:6]:
                hit = match_indexed(pg, keys, sku)
                if hit is None:
                    continue
                if hit.kind != "exact_row":
                    # A sheet fetched by the product's own code: the code printed on a page
                    # full of ratings is enough. A brochure page with few values is not.
                    page_values = len(_TECH_VALUE.findall(pg.upper))
                    if page_values < 25:
                        continue
                    hit.flags.append(f"per_product_sheet_{page_values}_values_on_page")
                tmpl_hit, sha, tmpl_method = hit, doc.sha256, method
                break
            if tmpl_hit:
                break
        if tmpl_hit:
            verified.append(_verified(r, tmpl_hit, sha, tmpl_method, rule))
            stats["verified_template"] += 1
            continue
        if best:  # code printed but no technical row: a reviewer decides
            packets.append({"type": "row_review", "product_id": r["product_id"], "sku": sku,
                            "product_name": (r.get("product_name") or "")[:120],
                            "candidate": {"url": best.url, "page": best.page, "line": best.line,
                                          "key": best.key, "flags": best.flags}})
            unresolved.append(_unresolved(r, "code printed without technical row (review packet)",
                                          f"{best.url}#page={best.page}"))
            stats["held_mention"] += 1
            continue
        reason = ("replacement part: no part-level ratings row found" if "replacement part"
                  in (r.get("product_name") or "").lower() else "no exact code in indexed sources")
        nxt = "manufacturer parts catalog" if reason.startswith("replacement") else (
            "source_discovery packet" if not docs else "submittal / distributor identity bridge")
        unresolved.append(_unresolved(r, reason, nxt))
        stats["unresolved"] += 1
    learned["productive_pdfs"] = dict(hits_by_doc)
    return verified, unresolved, packets, {"stats": stats, "learned": learned}


def _verified(r: dict, hit: PageHit, sha: str, method: str, rule: dict) -> dict:
    flags = list(hit.flags)
    if rule.get("hold_reason"):
        flags.append("hold:" + rule["hold_reason"])
    if "replacement part" in (r.get("product_name") or "").lower():
        flags.append("replacement_part")
    bridged = hit.key not in (r["sku"].strip(), (r.get("factory_part_number") or "").strip())
    evidence = (f"p{hit.page}: exact '{hit.key}'"
                + (f" (identity bridge for {r['sku'].strip()})" if bridged else "")
                + f"; values {', '.join(hit.values[:8])}; row: {hit.line}")
    return {"product_id": r["product_id"], "manufacturer_id": r.get("manufacturer_id", ""),
            "manufacturer": r.get("manufacturer", ""), "sku": r["sku"],
            "spec_sheet_url": f"{hit.url}#page={hit.page}",
            "evidence_url": r.get("product_url", ""), "pdf_page": hit.page,
            "verification_method": method, "evidence": evidence, "issue_flag": ";".join(flags),
            "pdf_sha256": sha}


def _unresolved(r: dict, reason: str, nxt: str) -> dict:
    return {"product_id": r["product_id"], "manufacturer_id": r.get("manufacturer_id", ""),
            "manufacturer": r.get("manufacturer", ""), "sku": r.get("sku", ""),
            "reason": reason, "next_source": nxt}


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


async def resolve_batch(args: argparse.Namespace) -> dict[str, Any]:
    t0 = time.monotonic()
    run = Path(args.run_dir)
    run.mkdir(parents=True, exist_ok=True)
    rows = _read_csv(Path(args.input))
    exclude: set[str] = set()
    for p in args.exclude or []:
        exclude |= {r["product_id"] for r in _read_csv(Path(p))}
    rows = [r for r in rows if r["product_id"] not in exclude]
    if args.manufacturer:
        rows = [r for r in rows if r.get("manufacturer") in set(args.manufacturer)]
    if args.limit:
        rows = rows[: args.limit]
    rules = load_rules(Path(args.rules))
    known = [r for p in args.known_good or [] for r in _read_csv(Path(p))]
    for m, tmpls in learn_url_templates(known).items():
        rule = rules.setdefault(m, {})
        rule["url_templates"] = list(dict.fromkeys(rule.get("url_templates", []) + tmpls))
    by_mfr: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_mfr[r.get("manufacturer") or "?"].append(r)
    verified, unresolved, packets = [], [], []
    per_mfr: dict[str, dict] = {}
    log = (lambda s: print(s, flush=True)) if not args.quiet else (lambda s: None)
    async with contextlib.AsyncExitStack() as stack:
        client = await stack.enter_async_context(
            httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True))
        f = Fetcher(client, Path(args.cache), delay=args.delay)
        if getattr(args, "browser_fallback", False):
            from catalog_skills.playwright_fetch import fallback_browser
            f.browser = await stack.enter_async_context(fallback_browser())
        for m, mrows in sorted(by_mfr.items(), key=lambda kv: -len(kv[1])):
            v, u, p, info = await resolve_manufacturer(
                f, m, mrows, rules.get(m, {}), discover=not args.no_discover,
                max_pdfs=args.max_pdfs, log=log)
            verified += v
            unresolved += u
            packets += p
            per_mfr[m] = {"products": len(mrows), "verified": len(v), **dict(info["stats"])}
            prod = info["learned"].get("productive_pdfs") or {}
            if prod:
                rule = rules.setdefault(m, {})
                rule["pdfs"] = list(dict.fromkeys(rule.get("pdfs", []) + sorted(prod)))
        requests, nbytes, blocked = f.requests, f.bytes, dict(f.blocked)
    _write_csv(run / "verified.csv", VERIFIED_FIELDS, verified)
    _write_csv(run / "unresolved.csv", UNRESOLVED_FIELDS, unresolved)
    with (run / "decision_packets.jsonl").open("w") as fh:
        for p in packets:
            fh.write(json.dumps(p) + "\n")
    save_rules(Path(args.rules), rules)
    summary = {
        "input_rows": len(rows), "verified": len(verified),
        "verified_unique_products": len({r["product_id"] for r in verified}),
        "verified_held_by_rule": sum("hold:" in r["issue_flag"] for r in verified),
        "unique_documents": len({r["spec_sheet_url"].split("#")[0] for r in verified}),
        "unresolved": len(unresolved), "decision_packets": len(packets),
        "model_calls": 0, "http_requests": requests, "bytes_downloaded": nbytes,
        "refused": blocked, "elapsed_s": round(time.monotonic() - t0, 1),
        "by_method": dict(Counter(r["verification_method"] for r in verified)),
        "by_manufacturer": per_mfr,
        "unresolved_reasons": dict(Counter(r["reason"][:60] for r in unresolved).most_common(15)),
    }
    (run / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


_NO_IMAGE = re.compile(r"coming.?soon|placeholder|no.?image|default", re.I)
_IMAGE_KEY = re.compile(r"image|thumb|photo", re.I)
_LABEL_KEY = re.compile(r"^(displayname|display_name|title|label)$", re.I)


def record_fields(payload: Any, sku: str, base_url: str) -> dict[str, str]:
    """Product fields an identity API holds for exactly this SKU, read from its record and parents.

    The record is the dict whose identifier field equals the SKU (same test as `bridge_keys`).
    Its parents' display names, outermost first, form the category path; the nearest image wins.
    Returns {} when no record or more than one record matches (ambiguous).
    """
    want = norm(sku)
    found: list[list[dict]] = []

    def walk(node: Any, chain: list[dict]) -> None:
        if isinstance(node, dict):
            chain = [*chain, node]
            if any(isinstance(v, str) and _is_id_field(k) and norm(v) == want
                   for k, v in node.items()):
                found.append(chain)
            for v in node.values():
                walk(v, chain)
        elif isinstance(node, list):
            for v in node:
                walk(v, chain)

    walk(payload, [])

    def ids(rec: dict) -> dict:
        return {k: v for k, v in rec.items() if isinstance(v, str) and _is_id_field(k)}

    # The same model listed on two product pages is one record; differing records are ambiguous.
    if not found or any(ids(c[-1]) != ids(found[0][-1]) for c in found):
        return {}
    chain = found[0]
    rec = chain[-1]
    out = {k: v.strip() for k, v in rec.items()
           if isinstance(v, str) and v.strip() and _is_id_field(k)}
    path: list[str] = []
    for node in chain:
        for k, v in node.items():
            if isinstance(v, str) and v.strip() and _LABEL_KEY.match(k) and v.strip() not in path:
                path.append(v.strip())
            if isinstance(v, dict):  # nested parents, e.g. Series -> Class -> Category
                for _kk, vv in _nested_labels(v):
                    if vv not in path:
                        path.insert(0, vv)
    def own_image(node: dict) -> str:
        img = next((v for k, v in node.items()
                    if isinstance(v, str) and v.strip() and _IMAGE_KEY.search(k)
                    and not _NO_IMAGE.search(v)), "")
        return urljoin(base_url, img.strip()) if img else ""

    # A part's photo is not its parent heater's photo: keep the family image apart.
    image = own_image(rec)
    family = next((i for i in map(own_image, reversed(chain[:-1])) if i), "")
    if family:
        out["family_image_url"] = family
    if path:
        out["category_path"] = " > ".join(path)  # category > class > series > product > table
    if image:
        out["image_url"] = image
    return out


def _nested_labels(node: dict) -> list[tuple[str, str]]:
    """Display names of a nested parent object, innermost first (Series, Class, Category)."""
    out = []
    for k, v in node.items():
        if isinstance(v, str) and v.strip() and _LABEL_KEY.match(k):
            out.append((k, v.strip()))
        elif isinstance(v, dict):
            out += _nested_labels(v)
    return out


def export_fields(input_csv: Path, out_csv: Path, rules: dict, cache: Path) -> dict[str, int]:
    """Offline: product fields from cached identity-API responses. No request, no model."""
    rows = list(csv.DictReader(input_csv.open(newline="")))
    stats: Counter[str] = Counter()
    out = []
    for r in rows:
        api = ((rules.get(r["manufacturer"]) or {}).get("identity_api") or {}).get("url")
        sku = (r.get("sku") or "").strip()
        if not api or not sku:
            continue
        url = api.format(sku=quote(sku, safe=""))
        path = cache / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".json")
        if not path.exists():
            stats["not_cached"] += 1
            continue
        try:
            got = record_fields(json.loads(path.read_text()), sku, url)
        except ValueError:
            got = {}
        stats["filled" if got else "no_exact_record"] += 1
        if got:
            out.append({"product_id": r["product_id"], "manufacturer": r["manufacturer"],
                        "sku": sku, **got, "source": url})
    if out:
        cols = list(dict.fromkeys(k for o in out for k in o))
        with out_csv.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(out)
    return {"rows": len(rows), **stats}


_PDF_URL = re.compile(r"""(?:https?:)?//[^\s"'<>()\\]+?\.pdf\b|/[^\s"'<>()\\]+?\.pdf\b""", re.I)
_OTHER_LANG = re.compile(r"[-_](FR|ES|DE|IT|PT|ZH|JA)(?=[-_.])|[-_](fr|es)[-_]", re.I)


_PAGE_DOC_SKIP = re.compile(
    r"declaration|rohs|reach|prop.?65|tsca|conflict|ul-|certif|warrant|install|instruction|"
    r"manual|sds|msds|terms|policy|case.?stud|brochure|w-?9|credit|pric(e|ing)", re.I)


def product_page_pdfs(html: str, base: str, keys: list[str]) -> list[str]:
    """PDFs a product page links (anchors or embedded state) whose file name carries its code.

    Site-wide catalogs in the menu do not carry the code and are dropped. Spec sheets and
    English versions rank first.
    """
    text = (html or "").replace("\\u002F", "/").replace("\\/", "/")
    wanted = [norm(k) for k in keys if usable_key(k)]
    out = []
    for m in _PDF_URL.finditer(text):
        url = urljoin(base, m.group())
        name = norm(url.rsplit("/", 1)[-1].removesuffix(".pdf").removesuffix(".PDF"))
        if any(w and w in name for w in wanted):
            out.append(url)
    # Documents the page itself labels as its spec / data sheet keep their place even when
    # their file name is opaque (Hubbell: CRT-15S.pdf is the drawing, the sheet is
    # BUSH-MER-SF-EN-03933.pdf under a "SPECIFICATIONS" label in the embedded state).
    prev = 0
    for m in _PDF_URL.finditer(text):  # label = text since the previous PDF, last 60 chars
        label = text[max(prev, m.start() - 60):m.start()]
        prev = m.end()
        name = m.group().rsplit("/", 1)[-1]
        if (_SHEET_LABEL.search(name) or _SHEET_LABEL.search(label)) \
                and not _PAGE_DOC_SKIP.search(name):
            out.append(urljoin(base, m.group()))
    if not out:  # the product's own page: its documents may have opaque names (nvent.widen.net)
        out = [urljoin(base, m.group()) for m in _PDF_URL.finditer(text)
               if not _PAGE_DOC_SKIP.search(m.group().rsplit("/", 1)[-1])]
    out = list(dict.fromkeys(out))
    return sorted(out, key=lambda u: (bool(_OTHER_LANG.search(u.rsplit("/", 1)[-1])),
                                      "spec" not in u.lower(), u))


_SHEET_LABEL = re.compile(r"spec[\s_-]?sheet|specifications?\b|data[\s_-]?sheet|cut[\s_-]?sheet",
                          re.I)
_SHEET_NAME = re.compile(r"^[^-]+-(.+?)-SPEC(?:-[A-Z]{2})?(?:-\d+)?$", re.I)


def page_id_sheets(html: str, page_url: str, sku: str) -> list[tuple[str, str]]:
    """(spec sheet URL, catalog number) when the SKU is only the page's own id.

    Some catalogs stored the product page id (`.../p/10389257`) as the SKU. The page's spec
    sheet is named after the real catalog number (`WDK_MX-VHC1041-SPEC-EN.pdf`); that number
    becomes the key, and the PDF must still print it to count.
    """
    if norm(sku) != norm(urlsplit(page_url).path.rstrip("/").rsplit("/", 1)[-1]):
        return []
    text = (html or "").replace("\\u002F", "/").replace("\\/", "/")
    out = []
    for m in _PDF_URL.finditer(text):
        url = urljoin(page_url, m.group())
        stem = url.rsplit("/", 1)[-1][:-4]
        got = _SHEET_NAME.match(stem)
        if got and usable_key(got.group(1)) and not _OTHER_LANG.search(stem + ".pdf"):
            out.append((url, got.group(1)))
    return list(dict.fromkeys(out))


def apply_decisions(run_dir: Path, answers: Path) -> dict[str, int]:
    """Merge reviewer answers ({product_id, verdict: accept|reject, reason}) into verified.csv.

    An accepted row keeps the packet's page reference and is marked `+review` so its origin
    stays visible; a reviewed rule worth reusing belongs in spec_rules.json, not here.
    """
    packets = {}
    for line in (run_dir / "decision_packets.jsonl").read_text().splitlines():
        p = json.loads(line)
        if p.get("type") == "row_review":
            packets[str(p["product_id"])] = p
    unresolved = {r["product_id"]: r for r in _read_csv(run_dir / "unresolved.csv")}
    verified = _read_csv(run_dir / "verified.csv")
    n = Counter()
    for line in answers.read_text().splitlines():
        a = json.loads(line)
        pid = str(a.get("product_id"))
        if a.get("verdict") != "accept" or pid not in packets or pid not in unresolved:
            n["skipped"] += 1
            continue
        c, u = packets[pid]["candidate"], unresolved.pop(pid)
        verified.append({**u, "spec_sheet_url": f"{c['url']}#page={c['page']}",
                         "pdf_page": c["page"], "evidence_url": "",
                         "verification_method": "manufacturer_document_code_mention+review",
                         "evidence": f"p{c['page']}: '{c['key']}' row: {c['line']}; "
                                     f"review: {a.get('reason', '')[:200]}",
                         "issue_flag": ";".join(c.get("flags", []))})
        n["accepted"] += 1
    _write_csv(run_dir / "verified.csv", VERIFIED_FIELDS, verified)
    _write_csv(run_dir / "unresolved.csv", UNRESOLVED_FIELDS, list(unresolved.values()))
    return dict(n)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="spec_resolve", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve", help="resolve spec sheets for a product CSV")
    r.add_argument("--input", required=True, help="CSV: product_id, manufacturer, sku, ...")
    r.add_argument("--run-dir", required=True)
    r.add_argument("--rules", default=str(DEFAULT_RULES))
    r.add_argument("--cache", default=str(DEFAULT_CACHE))
    r.add_argument("--known-good", action="append", help="verified CSV(s) to learn URL templates")
    r.add_argument("--exclude", action="append", help="CSV(s) whose product_ids are skipped")
    r.add_argument("--manufacturer", action="append")
    r.add_argument("--limit", type=int)
    r.add_argument("--delay", type=float, default=1.0, help="seconds between requests per host")
    r.add_argument("--max-pdfs", type=int, default=40)
    r.add_argument("--no-discover", action="store_true")
    r.add_argument("--browser-fallback", action="store_true",
                   help="retry pages refused to plain HTTP (403/bot screen) in a browser; "
                        "MCP in a harness, Python Playwright elsewhere")
    r.add_argument("--quiet", action="store_true")
    d = sub.add_parser("discover", help="literature pages, PDFs and API candidates for a site")
    d.add_argument("--url", required=True, action="append")
    d.add_argument("--cache", default=str(DEFAULT_CACHE))
    d.add_argument("--delay", type=float, default=1.0)
    a = sub.add_parser("apply-decisions", help="merge reviewer answers into a run")
    a.add_argument("--run-dir", required=True)
    a.add_argument("--answers", required=True)
    e = sub.add_parser("fields", help="offline: product fields from cached identity-API data")
    e.add_argument("--input", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--rules", default=str(DEFAULT_RULES))
    e.add_argument("--cache", default=str(DEFAULT_CACHE))
    s = sub.add_parser("stored", help="verify supplied document text and tables without fetching")
    s.add_argument("--input", required=True)
    s.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "stored":
        from .spec_stored import verify_stored

        print(json.dumps(verify_stored(Path(args.input), Path(args.out))))
        return 0
    if args.cmd == "fields":
        print(json.dumps(export_fields(Path(args.input), Path(args.out),
                                       load_rules(Path(args.rules)), Path(args.cache))))
        return 0
    if args.cmd == "resolve":
        print(json.dumps(asyncio.run(resolve_batch(args)), indent=2))
    elif args.cmd == "discover":
        async def _go() -> dict[str, Any]:
            async with httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True) as c:
                return await discover_sources(Fetcher(c, Path(args.cache), delay=args.delay),
                                              args.url)
        print(json.dumps(asyncio.run(_go()), indent=2))
    else:
        print(json.dumps(apply_decisions(Path(args.run_dir), Path(args.answers))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["PageHit", "bridge_keys", "bundle_api_candidates", "garbled_ratio", "is_index_page",
           "key_pattern", "learn_url_templates", "match_page", "page_links", "placeholder_reason",
           "tech_values", "usable_key"]
