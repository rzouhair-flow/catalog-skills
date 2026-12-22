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

## Run 01-06 (2026-12-11 04:40-05:08, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- Squarespace, en-US North America; French site sistemalux-fr.com out. 02 pass 88 (include regex from the site's view-all listings, G1); 03/05 pass flagged: sku series (model codes; orderable codes only in the iGuzzini configurator, link recorded); 06 pass 88/88.
- Coverage /88: name, image, spec_sheet (229 distinct), configurator 88; specs 87; installation, ies 86; drawing_cad 84; sku 78; bim 75; catalog 36; category 0.
- sample REF 102: 87 matched; spec sheet +82, sku +74 (series); 6 Shift PDF rows tied to /shift-bollard and /shift-pole; 14 rows use a PDF as product URL.
- Gaps G1-G8 in skill-gaps.md (survey blind to Squarespace; playbook steps overwrite each other, no fallback).
