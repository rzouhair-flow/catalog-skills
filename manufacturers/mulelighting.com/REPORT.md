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

## Run 01-06 (2026-12-11, about 35 min, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- 01 pass; 02 pass 229 urls (from 33 /product-category/ listings = WP core sitemap; engine read stale 2019 sitemap, G1); 03 pass flagged: sku series code (hand routes, survey 0/30, G2); 04 pass; 05 pass flagged 12/12 core fields; 06 pass 229/229.
- 06 coverage /229: sku, name, description, image 229; specs 228; spec_sheet 227; installation 100; drawing_cad 48. Not published: category, manual, certificate, sds, catalog, lifecycle, ETIM.
- sample REF 185: sku 182 (+182), spec sheet 181 (+180), image 182; 3 REF URLs are 404.
- Open: csc-series sheets lack the heading; spec-link titles hold model codes (possible children step).

## lighting (2026-12-13, gap lead, plain HTTP 15 requests, 0 browser loads, 0 blocks)
- Gap rows 229 (catalog 229, install 129, spec_sheet 2). Cache: 0/229 mule pages in runs/_cache, so 13 pages re-read over rung 1 (05_check_12/output/lighting/).
- Per field before -> after: spec_sheet 2 -> 1 (csc-series: 4 CSC-*-SERIES.pdf, no heading, G3); install 129 -> 129 (12/12 sampled pages have no install link anywhere: not published there); catalog 229 -> 229 (site-wide BUYERS-GUIDE only: not published).
- New products: 0 (wp-sitemap-posts-mule_products-1.xml 229 = product-urls.txt 229). Browse list 0 lines, so no capture.js / splits.
- Outputs: 06_run/output/lighting-results.csv (229 lines, found 1, page_only 228), lighting-summary.json, 02_discover/output/lighting-still-missing.csv.
