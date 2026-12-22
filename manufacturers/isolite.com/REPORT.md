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

## Run 01-06 (2026-12-11 04:30-05:05, rung 1 plain HTTP, Crawl-delay 10, 0 blocks; coordinator wrote this from the hand-back)
- 02 pass 144; 03/05 pass flagged: sku series; 06 pass 144/144.
- Coverage /144: sku, name, description, category, image, specs, spec_sheet 144; installation 118; drawing_cad 67; manual 8. 26 pages are category "Discontinued Products".
- sample REF 114: 110 covered (5 via 301); sku +110 (series), spec sheet 2->110 (maker PDFs replace 2 lighting.exchange copies), image 110.
- Gaps: G1 CDATA kept in sitemap URLs; G2 HTML entities in JSON-LD category; G3 05 contract hard-coded --delay 2 (fixed in pack).

## lighting (2026-12-13, fixed proxy, 0 browser pages, 0 blocks)
- Gap rows 144 (runs/lighting-gaps-2026-12-13/gap-urls/isolite.com.csv): catalog 144 -> 144, install 22 -> 22; both `not published` (catalog = site-wide selection guide only; install = downloads box read in full, no install link). Cache held 0/144 pages; no playbook change needed.
- New products: sitemap 146 /products/ vs 144 listed -> 1 new (mvhlw/, captured plain HTTP: sku MVHLW, name, description, image, spec sheet). Listings: 119 links, all in sitemap.
- lighting-results.csv 145 URL keys, dupcheck GATE PASS; variant pages same sku: 1 (E3X).
- Feed ask: a maker product export (part numbers + spec/install URLs) would replace pages; not requested from this run.
