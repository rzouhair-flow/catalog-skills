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

## sample gap2 run (fixed proxy)

| Stage | check.md |
|---|---|
| 01 | pass (US locale, 22 REF pages; robots.txt 404) |
| 02 | pass 22 urls |
| 03 | pass flagged: manual browser survey (links appear only after a menu click) |
| 04 | pass flagged: browser playbook (capture.js + build_results.py) |
| 05 | pass 22/22 REF pages |
| 06 | pass 22/22 |

- Rows in REF: 91 (no_spec_sheet 77, no_description 14). Outcomes: found 89, page_only 2.
- Filled: spec sheet 77/77 (per-finish drawing PDFs from the Downloads menu), description 12/14, install guide 77 (User guides links), certificate 0, image 77 (already stored / hero).
- page_only: LMK8011-40, LMK8011-50: card shows only the code and pipe size (drawing PDFs recorded anyway).
- Time about 10 min, 22 page loads, rung 3 fixed proxy, 1 tab, 10 s gap. Blocks: none.
- Top gaps: (1) spec sheets are dimensional drawings shared by all heights of a finish, not per-height sheets; (2) accessory descriptions are short card texts; (3) no certificates published.
- Results: [gap2-results.csv](06_run/output/gap2-results.csv), [gap2-summary.json](06_run/output/gap2-summary.json)
