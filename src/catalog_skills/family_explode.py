"""Turn a family product page into its orderable parts, deterministically.

A family row (one product page, SKU = a page id or photo name) hides the real part numbers.
Manufacturers publish them as a structured parts table on the page itself:

- nVent: `<spec-table data-column-defs=... data-row-data=...>` (JSON in HTML attributes).

Each part keeps its catalog number, its own page URL, and every spec column with the
manufacturer's header name. No model call.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html as htmllib
import json
import re
from pathlib import Path
from urllib.parse import urljoin

_SPEC_TABLE = re.compile(r"<spec-table\b([^>]*)>", re.I)
_ATTR = re.compile(r'(data-column-defs|data-row-data)="([^"]*)"')
_HREF = re.compile(r"href='([^']+)'")
_TAG = re.compile(r"<[^>]+>")


def spec_table_parts(page_html: str, base_url: str) -> list[dict[str, object]]:
    """Parts listed in nVent-style `<spec-table>` elements: catalog number, url, specs."""
    parts: dict[str, dict[str, object]] = {}
    for m in _SPEC_TABLE.finditer(page_html or ""):
        attrs = dict(_ATTR.findall(m.group(1)))
        try:
            cols = json.loads(htmllib.unescape(attrs.get("data-column-defs", "[]")))
            rows = json.loads(htmllib.unescape(attrs.get("data-row-data", "[]")))
        except ValueError:
            continue
        if 'data-grid-type="transposed"' in m.group(1):
            _transposed(cols, rows, base_url, parts)
            continue
        headers = {c["field"]: c.get("headerName") or c["field"] for c in cols if "field" in c}
        for row in rows:
            code = str(row.get("catalog_number") or _TAG.sub("", str(row.get("sku", "")))).strip()
            if not code:
                continue
            link = _HREF.search(str(row.get("sku", "")))
            specs = {}
            for field, header in headers.items():
                if field == "sku":
                    continue
                value = _TAG.sub("", str(row.get(field, ""))).strip()
                if value:
                    specs[header] = value
            part = parts.setdefault(code, {"catalog_number": code, "part_url": "", "specs": {}})
            if link and not part["part_url"]:
                part["part_url"] = urljoin(base_url, link.group(1).replace("\\/", "/"))
            part["specs"].update(specs)  # several tables (imperial/metric) merge into one part
    return list(parts.values())


def _transposed(cols: list, rows: list, base_url: str, parts: dict) -> None:
    """Parts are columns (header = linked catalog number); each row is one spec (`label`)."""
    for c in cols:
        field, header = c.get("field"), str(c.get("headerName") or "")
        if not field or field == "label":
            continue
        code = _TAG.sub("", htmllib.unescape(header)).strip()
        if not code:
            continue
        link = _HREF.search(header)
        part = parts.setdefault(code, {"catalog_number": code, "part_url": "", "specs": {}})
        if link and not part["part_url"]:
            part["part_url"] = urljoin(base_url, link.group(1).replace("\\/", "/"))
        for row in rows:
            label = _TAG.sub("", str(row.get("label", ""))).strip()
            value = _TAG.sub("", str(row.get(field, ""))).strip()
            if label and value:
                part["specs"][label] = value


_CODE_HEADER = re.compile(r"^(catalog|cat\.?|part|item|model|order(ing)?|article)"
                          r"\s*(no\.?|number|#|code)?$|^sku$", re.I)
_TABLE = re.compile(r"<table\b.*?</table>", re.I | re.S)
_ROW = re.compile(r"<tr\b.*?</tr>", re.I | re.S)
_CELL = re.compile(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", re.I | re.S)
_A = re.compile(r"<a\b[^>]*href=[\"']([^\"'#]+)[\"']", re.I)


def _looks_like_code(s: str) -> bool:
    return 2 < len(s) <= 40 and any(c.isdigit() for c in s) and s.count(" ") <= 1


def html_table_parts(page_html: str, base_url: str) -> list[dict[str, object]]:
    """Plain <table>s whose header names a code column (Catalog Number, Part No., SKU...)."""
    parts: dict[str, dict[str, object]] = {}
    for t in _TABLE.findall(page_html or ""):
        rows = [[htmllib.unescape(_TAG.sub(" ", c)).split() for c in _CELL.findall(r)]
                for r in _ROW.findall(t)]
        rows = [[" ".join(c) for c in r] for r in rows if r]
        if len(rows) < 2:
            continue
        head = rows[0]
        col = next((i for i, h in enumerate(head) if _CODE_HEADER.match(h.strip())), None)
        if col is None:
            continue
        for r in rows[1:]:
            if col >= len(r) or not _looks_like_code(r[col]):
                continue
            specs = {head[i]: v for i, v in enumerate(r) if i != col and i < len(head) and v}
            part = parts.setdefault(r[col], {"catalog_number": r[col], "part_url": "", "specs": {}})
            part["specs"].update(specs)
    return list(parts.values())


def child_link_parts(page_html: str, page_url: str) -> list[dict[str, object]]:
    """Links to sibling product pages built like this one (TE: /en/product-<code>.html):
    same directory, same name prefix and extension; the varying part is the code."""
    from urllib.parse import urlsplit
    own = urlsplit(page_url).path
    d, _, name = own.rpartition("/")
    stem, dot, ext = name.partition(".")
    prefix = stem.split("-", 1)[0] + "-" if "-" in stem else ""
    if not prefix:
        return []
    parts: dict[str, dict[str, object]] = {}
    for href in _A.findall(page_html or ""):
        u = urljoin(page_url, htmllib.unescape(href))
        path = urlsplit(u).path
        pd, _, pn = path.rpartition("/")
        same_shape = pn.startswith(prefix) and (not dot or pn.endswith("." + ext))
        if pd != d or path == own or not same_shape:
            continue
        code = pn[len(prefix):].rsplit("." + ext, 1)[0] if dot else pn[len(prefix):]
        if _looks_like_code(code) and code.upper() != stem[len(prefix):].upper():
            parts.setdefault(code, {"catalog_number": code, "part_url": u, "specs": {}})
    return list(parts.values())


def page_parts(page_html: str, url: str) -> tuple[str, list[dict[str, object]]]:
    """Richest source first: structured spec tables, then HTML tables, then child links."""
    for name, fn in (("spec_table", spec_table_parts), ("html_table", html_table_parts),
                     ("child_links", child_link_parts)):
        found = fn(page_html, url)
        if found:
            return name, found
    return "", []


def explode_csv(input_csv: Path, cache: Path, out_csv: Path) -> dict[str, int]:
    """Offline: children for every input row whose product page is in the resolver cache."""
    stats = {"families": 0, "page_cached": 0, "with_parts": 0, "parts": 0}
    out = []
    for r in csv.DictReader(input_csv.open(newline="")):
        stats["families"] += 1
        url = (r.get("product_url") or "").strip()
        key = cache / hashlib.sha256(url.encode()).hexdigest()[:24]
        rendered, page = key.with_suffix(".rendered.html"), key.with_suffix(".html")
        page = rendered if rendered.exists() else page  # JS-built parts lists live in the render
        if not page.exists():
            continue
        stats["page_cached"] += 1
        source, parts = page_parts(page.read_text(errors="replace"), url)
        if parts:
            stats["with_parts"] += 1
        for p in parts:
            stats["parts"] += 1
            out.append({"family_product_id": r["product_id"], "manufacturer": r["manufacturer"],
                        "manufacturer_id": r.get("manufacturer_id", ""),
                        "family_sku": r.get("sku", ""), "family_url": url,
                        "catalog_number": p["catalog_number"], "part_url": p["part_url"],
                        "parts_source": source,
                        "specs_json": json.dumps(p["specs"], ensure_ascii=False)})
    if out:
        with out_csv.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(out[0]))
            w.writeheader()
            w.writerows(out)
    return stats


async def render_missing(input_csv: Path, cache: Path, delay: float) -> dict[str, int]:
    """Render family pages whose cached HTML yields no parts (lists built by JavaScript).
    Uses the pack's browser fetcher; robots.txt and the per-host delay still apply."""
    import httpx

    from catalog_skills.catalog_ops import _DEFAULT_HEADERS
    from catalog_skills.domain_memory import is_cloudflare_or_waf_html
    from catalog_skills.playwright_fetch import fallback_browser
    from catalog_skills.spec_resolve import Fetcher

    stats = {"rendered": 0, "skipped_robots": 0, "failed": 0}
    todo = []
    for r in csv.DictReader(input_csv.open(newline="")):
        url = (r.get("product_url") or "").strip()
        key = cache / hashlib.sha256(url.encode()).hexdigest()[:24]
        page = key.with_suffix(".html")
        has = page.exists() and page_parts(page.read_text(errors="replace"), url)[1]
        if url.startswith("http") and not has and not key.with_suffix(".rendered.html").exists():
            todo.append((url, key.with_suffix(".rendered.html")))
    async with httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True) as client, \
            fallback_browser() as browser:
        f = Fetcher(client, cache, delay=delay)
        for url, out in dict(todo).items():
            if not await f._allowed(url):
                stats["skipped_robots"] += 1
                continue
            await f._wait(httpx.URL(url).host)
            try:
                _, html = await browser.fetch_html(url, wait_seconds=4.0)
            except Exception:  # one failed render is a count, not a crash
                stats["failed"] += 1
                continue
            if not html or is_cloudflare_or_waf_html(html) or "<title>Access Denied" in html:
                stats["failed"] += 1  # a bot screen is not the page: never cache it
                continue
            out.write_text(html)
            stats["rendered"] += 1
    return stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="family_explode", description=__doc__.split("\n")[0])
    ap.add_argument("--input", required=True)
    ap.add_argument("--cache", default="runs/_cache/spec-resolve")
    ap.add_argument("--out", required=True)
    ap.add_argument("--render", action="store_true",
                    help="first render pages whose cached HTML has no parts list (JS-built)")
    ap.add_argument("--delay", type=float, default=3.0)
    a = ap.parse_args(argv)
    if a.render:
        import asyncio
        print(json.dumps(asyncio.run(render_missing(Path(a.input), Path(a.cache), a.delay))))
    print(json.dumps(explode_csv(Path(a.input), Path(a.cache), Path(a.out))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
