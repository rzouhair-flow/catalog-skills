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

## Run 01-06 (2026-12-11, rung 1 HTTP DELAY 2, 0 blocks; coordinator wrote this from the hand-back)
- 02 pass 58 (integrid 403 dead; agent slip: fetched unstated pager pages 5-7, same links); 03/05 pass flagged: sku series; 06 pass 58/58.
- Coverage /58: sku, name, specs, image 58; spec_sheet 57; drawing_cad, description 49; certificate 48; installation 46; catalog 35.
- sample REF 37: 36 gain sku + image, 35 a spec sheet.
