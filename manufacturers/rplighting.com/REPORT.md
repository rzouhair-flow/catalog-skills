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

## Run 01-06 (2026-12-11 02:09-02:34, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- 01 pass; 02 pass 429 urls (`--include '/rpl_product/'` after the product_path filter picked 3 landing pages, G1); 03 pass flagged: sku mixed (model code or "<code> Series"); 04 pass; 05 pass flagged 12/12; 06 pass 423/429, +6 via fallback variant replayed from cache = 429/429.
- 06 coverage /429: name 429, sku 428 (183 are series codes, 13 hold comma-separated finish codes), image 424, specs 422, category 419, spec_sheet 398, installation 206, drawing_cad 188, description 137, children 44 pages / 112 codes; manual, catalog, lifecycle not published.
- sample REF 247 rows: 202 same URL, 37 now 301 to a listed URL, 8 are 404. Gained: sku 238/247 (was 0), spec sheet 233/247 (was 167), image 238/247.
- Open: series pages' orderable codes live in spec-sheet ordering tables (07/08 or spec-resolve). Gaps G1-G9 in skill-gaps.md.
