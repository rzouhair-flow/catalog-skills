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

## Run 01-06 (2026-12-11, ~35 min, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- www.paclights.com (WooCommerce, en-US); go.paclights.com is redirect-only. 02 pass 79 (product sitemap 56 + 23 older/discontinued); 03/05 pass flagged: sku series; 06 pass 79/79.
- Coverage /79: sku, name, category, image, spec_sheet 79; installation 76; specs 67; children 59 pages / 257 model codes; photometrics 24; lifecycle 20. DLC table and OpenLumen IES are loaded by internal AJAX: not used.
- sample REF 50: 49 mapped through the site's redirects (5 via landing pages' own product links; ref-map.tsv); sku +49 (series), spec sheet 1->49, image 49.
- Gaps G1-G5 in skill-gaps.md.
