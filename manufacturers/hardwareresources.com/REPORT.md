# Report: hardwareresources.com

## sample gap run (fixed proxy)

2026-12-11, 22:47-22:52 (about 5 min), playwright_proxy (CATALOG_PROXY_N=2), 1 tab, 5 s gap. Blocks: 0 in the browser (plain HTTP is geo-refused with 405; browser got 200).

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 1 urls |
| 03_survey | pass flagged: sample 1; routes hand-written |
| 04_playbook | pass flagged: learned 1 |
| 05_check_12 | pass flagged: 1/1, values 6/6 ok |
| 06_run | pass 1/1 |

- REF rows: 1.
- Outcomes: found 0, page_only 1, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 0, description 0, install guide 0, certificate 0 (image 1/1).
- Why page_only: Specifications, Installation/Assembly Instructions and Certifications rows are server-rendered empty; FEATURES/NOTES have no rows; only a Warranty PDF (salsify) is linked.
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps (skill-gaps.md):
1. G1: plain HTTP geo-refused (405); proxy browser needed even for robots.
2. G2: contracts assume >= 25 sample / 12 unseen; scope is 1 URL.
3. G3: no engine writer for per-REF-row results.

## sample gap2 run (fixed proxy)

2026-12-12, about 16:40-17:10 (about 30 min incl. splits), playwright_proxy, 1 tab, 10 s gap. Lead fixed proxy + splits 1, 2, 3, 5 (20 pages each; split-5 resumed 5 pages). Blocks: 0.

| stage | check.md |
|---|---|
| 01_scope | pass (first gap run) |
| 02_discover | pass 100 urls (gap2-check.md) |
| 03-05 | playbook reused unchanged; no re-prove needed |
| 06_run | pass 100/100 pages, 194 rows (gap2-check.md) |

- REF rows: 194 (no_spec_sheet 193, no_description 1) over 100 pages; 0 url_note rows; 0 pages reused from the first run.
- Outcomes: found 13, page_only 181, unavailable 0, not_found 0.
- Filled per gap: no_spec_sheet 13/193, no_description 0/1 (T-T-1Z-WC-RF has no description text; its spec sheet and install guide are published).
- Filled per field (exact rows): spec sheet 14, description 0, install guide 39, certificate 4, image 99.
- 95 rows are child codes on configurable family pages: flagged page_only (rules 1.3). Their family docs (warranty-only 60, install 25, cert 15, spec 4) are named in evidence.
- Output: `06_run/output/gap2-results.csv`, `gap2-summary.json`, merger `gap2-capture/build_results.py`.

Top 3 gaps (skill-gaps.md):
1. G5: 95 child-variant rows cannot be counted from the family page.
2. G4: 1 partial render needed a reload.
3. G3: no engine writer for per-REF-row results (build_results.py again).
