"""Links only: collect each product's document links from its page, download nothing else.

For rows that do not need proof now (out of scope, staging): the product page (HTML) is
fetched or read from cache; every document link on it is typed (spec sheet, catalog,
installation, manual, drawing/CAD, certificate, SDS); the fallback ladder is applied
without opening a PDF:

  linked_spec_sheet (unproven)  >  catalog_link (page to look up when needed)  >
  product_page_as_spec_sheet

Verification (stream the PDF, read the code, keep text + sha256) happens later, on
demand, for the rows that need proof: `resolve` on those rows only.

    python -m catalog_skills.links_only --input rows.csv --out-dir runs/<job>/links
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
from collections import Counter
from pathlib import Path

import httpx

from .domain_memory import is_cloudflare_or_waf_html
from .site_survey import DOC_FIELDS, observe
from .spec_resolve import _DEFAULT_HEADERS, Fetcher

LADDER = [("spec_sheet", "linked_spec_sheet_unproven"), ("catalog", "catalog_link")]


def links_for(page_html: str, url: str) -> tuple[dict[str, list[str]], str, str]:
    """(document links by type, fallback, fallback_url) for one product page."""
    o = observe(page_html, url)
    docs = {f: list(dict.fromkeys(str(it["value"]) for it in o.get(f, [])))
            for f in DOC_FIELDS if o.get(f)}
    for field, label in LADDER:
        if docs.get(field):
            return docs, label, docs[field][0]
    return docs, "product_page_as_spec_sheet", url


async def run(input_csv: Path, out_dir: Path, cache: Path, delay: float,
              skip: set[str]) -> dict:
    with input_csv.open(newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if r["product_id"] not in skip]
    out_dir.mkdir(parents=True, exist_ok=True)
    stats: Counter = Counter()
    links, docs_out = [], []
    async with httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True) as c:
        f = Fetcher(c, cache, delay=delay)
        urls = dict.fromkeys((r.get("product_url") or "").strip() for r in rows)
        pages = {url: asyncio.create_task(f.get(url, suffix=".html", max_bytes=8_000_000))
                 for url in urls if url.startswith("http") and "example.com" not in url}
        for i, r in enumerate(rows):
            if i and i % 250 == 0:
                print(f"  {i}/{len(rows)} rows, {f.requests} page requests", flush=True)
            url = (r.get("product_url") or "").strip()
            base = {"product_id": r["product_id"], "manufacturer": r["manufacturer"],
                    "sku": r["sku"], "product_url": url}
            if not url.startswith("http") or "example.com" in url:
                links.append({**base, "fallback": "", "fallback_url": "",
                              "note": "no usable product URL"})
                stats["no_url"] += 1
                continue
            status, body, _ = await pages[url]
            page = body.decode("utf-8", "replace") if body else ""
            if status != 200 or not page or is_cloudflare_or_waf_html(page):
                links.append({**base, "fallback": "", "fallback_url": "",
                              "note": f"page not read (HTTP {status})"})
                stats["page_not_read"] += 1
                continue
            docs, fb, fb_url = links_for(page, url)
            stats[fb] += 1
            links.append({**base, "fallback": fb, "fallback_url": fb_url,
                          "documents": "; ".join(f"{k} {len(v)}" for k, v in docs.items()),
                          "note": ""})
            docs_out += [{**base, "doc_type": k, "url": u} for k, v in docs.items() for u in v]
    cols = ["product_id", "manufacturer", "sku", "product_url", "fallback", "fallback_url",
            "documents", "note"]
    with (out_dir / "links.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(links)
    with (out_dir / "documents.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, ["product_id", "manufacturer", "sku", "product_url",
                                "doc_type", "url"])
        w.writeheader()
        w.writerows(docs_out)
    summary = {"rows": len(rows), "page_requests": f.requests, "bytes": f.bytes,
               "pdfs_downloaded": 0, "by_fallback": dict(stats),
               "documents_by_type": dict(Counter(d["doc_type"] for d in docs_out))}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="links_only")
    ap.add_argument("--input", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--cache", default="runs/_cache/spec-resolve")
    ap.add_argument("--delay", type=float, default=0.0)
    ap.add_argument("--skip-verified", help="verified.csv whose product_ids are skipped")
    a = ap.parse_args(argv)
    skip = set()
    if a.skip_verified:
        with open(a.skip_verified, newline="") as fh:
            skip = {r["product_id"] for r in csv.DictReader(fh)}
    print(json.dumps(asyncio.run(run(Path(a.input), Path(a.out_dir), Path(a.cache),
                                     a.delay, skip)), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
