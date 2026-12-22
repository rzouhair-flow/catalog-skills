# Report: <slug>

Filled from the stage outputs only; every number names the file it came from.

| Stage | check.md |
|---|---|
| 01-08 | paste `uv run python _tools/gate.py --status <M>` |

- **Hosts and brands:** from `01_scope/output/scope.md`.
- **Playbook check:** k/12 per field from `05_check_12/output/report.json`; value check from `values.md`.
- **Products found vs baseline:** replayed pages and matched variants from `06_run/output/`; baseline rows in `01_scope/output/rows.csv`.
- **Field coverage:** per field from `06_run/output/c###.json` reports.
- **Documents:** `07_links/output/summary.json` `documents_by_type`.
- **Findings:** `08_verify/output/quality.json`; untrusted rules from `spot-check.md`.
- **Blockers and gaps:** failed checks and [skill-gaps.md](skill-gaps.md) rows.
- **Next step:** one line.

There is no engine command yet that flattens the replay JSON into `products.csv` /
`documents.csv` / `families.csv`: hand over the chunk
JSONs, `.families.csv` and `.agent-tasks.jsonl` files instead of writing a converter.

## Run 01-06 (2026-12-11, ~45 min, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- Origin www.louispoulsen.com, en-us only (cookieless / 307s to en-gb; /en-us/ URLs answer 200; all 185 cached pages lang=en-us). 02 pass 185 (commercesitemap depth-3 /en-us/c/ URLs); 03/04/05 pass (family + single variants); 06 pass 185/185.
- Coverage /185: sku (default variant SAP number from the Cut sheet link), name, category, image, specs, spec_sheet, installation 185; description 179; children 127 family pages, 1,815 variant numbers.
- sample REF 87: 76 covered (old /catalog/ URLs 308 to /c/); sku 0->76, spec sheet 27->76, image 76; 10 REF URLs 404.
- Gaps: G1 survey found no sku route; G5 Download picker (IES, Revit, install PDF) is a JS dropdown with file ids only, not recorded; G3 no step fallback.

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 185 (catalog 185, description 6; 0 in done-urls) -> 185 URL keys. New products: 0 (en-us commercesitemap + sitemap: 185 product-depth URLs = 185 known; other 901 are categories, projects, editorial).
- Cache held 0 pages: section A = 06 records + 12-page plain-HTTP check (`05_check_12/output/lighting/check.md`) + 1 browser page (picker test).
- Per field, before -> after: catalog 185 -> 185 (not published as a link, G6: picker POSTs MultiDownload); description 6 -> 6 (no product copy on the 5 limited-edition-archive pages + round-straight-pole).
- Browser: 1 page load, browse list empty (stop early, rule 3.11). Live requests 17 plain HTTP, 0 blocks. dupcheck GATE PASS. Variant SKUs on 2+ URLs: 2.
- Files: `06_run/output/lighting-results.csv` (185 lines, page_only), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv` (185), `lighting-new-urls.txt` / `lighting-ref-urls.txt` (empty), `lighting-capture/build-results.py`.
- Next: 07 links, 08 verify. Feed ask: catalog pages exist per product only behind the download picker; ask Louis Poulsen for a part-number + document-URL export.
