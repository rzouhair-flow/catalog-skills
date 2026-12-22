# Report: glpllc.co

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

## sample gap run (fixed proxy)

2026-12-11, about 10 min, playwright_proxy (CATALOG_PROXY_N=3), 1 tab, >=5 s between loads. Blocks: 0 (4/4 HTTP 200, 0 redirects). robots: `*` group allows /products/ (AI-crawler groups ignored per D7).

| stage | check.md |
|---|---|
| 01_scope | pass (new workspace; origin https://www.glpllc.co) |
| 02_discover | pass 4 urls (REF stated URLs) |
| 03_survey | pass (survey 4/4 sku/name/image; docs 0/4) |
| 04_playbook | pass (hand-written Squarespace 7.1 routes; learned 1/1) |
| 05_check_12 | pass 3/3 unseen (only 3 exist) |
| 06_run | pass 4/4 (0 unmatched, 0 live requests) |

- REF rows: 4 (all `unresolved`, banner arms).
- Outcomes: found 0, page_only 4, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 0, description 0, install guide 0, certificate 0 (image 4/4, live gallery URL; REF image URLs are older uploads of the same files).
- Why page_only: each page shows title, one image, a one-line dimension excerpt ("Width: 29”" / "Width: 52”", not a description) and "COMING SOON!"; no document links anywhere in `main`.
- Note: 2 REF URLs carry an old "gt1413-traditional-lantern-..." slug; live titles match REF sku (DBA4-24-EH, 2DBA4-24).
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps (skill-gaps.md): G1 survey has no Squarespace 7.1 CSS routes; G2 12-page proof impossible on 4 URLs; G3 no per-REF-row writer.

## sample gap2 run (fixed proxy)

Small-sites lead, 2026-12-12 18:26-18:33 UTC (about 7 min). Rung 3: playwright_proxy visible browser, 1 tab, >= 10 s between loads.

| Stage | Result |
|---|---|
| 01-05 | reused from the first gap run (Squarespace playbook unchanged, no new routes, so no 12-page re-prove) |
| 02_discover | `gap2-ref-urls.txt`: 13 REF URLs (none captured in the first run) |
| 06_run | 10/13 loaded (200), 3 page.goto timeouts at 60 s (other pages answered, so not treated as a block; not retried) |

- REF rows: 13 (no_spec_sheet 13). Output: `06_run/output/gap2-results.csv`, `06_run/output/gap2-summary.json`.
- Outcomes: found 0, page_only 10, not_found 3 (timeouts: gc5742, gc6523, gr1016). Filled: spec sheet 0/13; install guide 0, certificate 0.
- Why: every loaded page prints "<MODEL> SPEC SHEET (coming soon)" with no link; 0 document links on 10/10 pages.
- Blocks: 0 (403/429/captcha 0).
- Top gap: spec sheets not yet published by GLP; re-check later.
