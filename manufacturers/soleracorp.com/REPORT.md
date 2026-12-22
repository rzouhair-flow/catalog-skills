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

## Run 01-06 (2026-12-11 03:21-03:38, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- Single brand, Canada; no robots.txt, no sitemap. http REF URLs 302 to a generic page; https same path is the product; unknown slugs return a 200 soft 404.
- 02 pass 273 urls (engine 0: read 15 menu listings, G1); 03 pass flagged: sku series (hand routes, survey 0/30, G2); 04 pass; 05 pass flagged (series + system variants); 06 pass 273/273.
- 06 coverage /273: sku (series), name, category, description, image 273; spec_sheet 271; specs 260; IES 208; installation 15; brochure 8.
- sample REF 185: 170 matched; sku (series) +170, spec sheet 169 (146 new), image 170; 9 dead soft-404s, 6 rows had a PDF as product URL.
- Orderable codes only in spec-sheet ordering tables (07/08).
