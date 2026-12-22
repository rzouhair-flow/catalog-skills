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

2026-12-12, about 18:18-18:22 UTC (about 5 min), playwright_proxy (CATALOG_PROXY_N=3), 1 tab, GAP 10 s. Blocks: 0 (14/14 pages 200). New workspace; 01-05 run briefly on the REF pages.

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 13 urls |
| 03_survey | pass flagged: manual survey |
| 04_playbook | pass flagged: browser playbook |
| 05_check_12 | pass flagged: 13/13 REF pages |
| 06_run | pass 13/13 |

- REF rows: 29 (all no_spec_sheet). Outcomes: found 0, page_only 29, unavailable 0, not_found 0.
- Filled: spec sheet 0/29, install guide 0, certificate 0, image 29.
- Why: no PDF on any product page; "Spec Sheets & Resource Downloads" goes to /resource-access/, a sign-up form. Not filled in (rules: never sign up).
- Output: `06_run/output/gap2-results.csv`, `gap2-summary.json`.

Top 3 gaps:
1. Spec sheets gated behind a lead form: needs a rep-firm or manufacturer contact, not a crawl.
2. 10/29 variant codes (POWERPAD LG3/SM3, EZ-GUARD sizes) are not printed on the family page.
3. No engine route for "gated library" outcome; recorded as page_only with evidence.
