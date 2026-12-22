# Report: harger.com

New workspace (no earlier harger.com run). Stages 01-06 only (sample gap brief).

## sample gap run (fixed proxy)

2026-12-11, 22:05-22:17 (about 12 min), playwright_proxy (CATALOG_PROXY_N=4), 1 tab, 5 s between loads. Blocks: 0 (44/44 pages 200, 0 redirects; `06_run/output/gap-capture.log`).

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 44 urls (gap scope: REF stated URLs, all in sitemap.xml, browser rung 3, all 200, family pages) |
| 03_survey | pass flagged: sku family (hand CSS routes; survey sample 0) |
| 04_playbook | pass |
| 05_check_12 | pass flagged: sku family (name/sku/category/image/specs 12/12; values.md 12/12 ok) |
| 06_run | pass 44/44 |

- REF rows: 112 (44 unique URLs after dropping `#main-content` / `#product-variations`); all 112 SKUs found in their page's Product Variations table.
- Outcomes: found 97, page_only 15, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 0, description 95, install guide 2, certificate 0 (image recorded 112/112).
- Why no spec sheets: every one of the 112 REF rows has an empty Documents cell on its own row (checked row by row). 26 rows sit in families where sibling codes do have a Technical Data Sheet (noted in evidence, not used: different product).
- Install guides: conductor-perpendicular-rail (SN-1438.pdf) and 3rd-rail-lug (embedded instruction image). grounding-foot-rail-top prints install notes as text only.
- Certificates: not published as links; listings appear only as text in Technical Notes ("cULus Listed 467", "UL Listed 486").
- page_only (15 rows, 5 pages): grounding-foot-rail-edge, grounding-foot-rail-top, power-web-connection-molds-w-type, siren-stations, tripods (no body text, no row documents).
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps (full list in skill-gaps.md):
1. G4: documents are per variation row; playbook reads them flat, so per-SKU sheets need the row join done outside the engine; no gap-results writer.
2. G2: survey does not recognise Drupal Commerce family pages (sample 0); hand CSS routes needed.
3. G3: in `--html-only` replay a later failing step empties a field an earlier step filled.

Not updated: `_shared/known-sites.md` (brief limits writes to manufacturers/harger.com). Suggested row: www.harger.com | rung 3 browser ok, no block, robots 200 no Crawl-delay, sitemap.xml 200 | family pages, per-row Documents icons.

## sample gap2 run (fixed proxy)

2026-12-12, 02:15-02:32 UTC (about 17 min), playwright_proxy, lead fixed proxy + 4 range agents (proxies 1, 2, 3, 5), HTML-only capture, 1 tab per browser, 5 s between loads. Blocks: 0.

| stage | gap2-check.md |
|---|---|
| 02_discover | pass 286/286 (285 REF URLs + sitemap candidate ground-plates-1; 33 cached from gap run, 253 captured) |
| 03_survey | pass (reused, no route change) |
| 04_playbook | pass (reused, no route change) |
| 05_check_12 | pass (reused, no route change) |
| 06_run | pass 284/286 (2 stated URLs 404) |

Capture per split (gap2-ref-urls.txt lines):

| split | proxy | lines | pages 200 | 404 | blocks |
|---|---|---|---|---|---|
| lead | 4 | 0-50 | 51 | 0 | 0 |
| 2 | 1 | 51-101 | 51 | 0 | 0 |
| 3 | 2 | 102-152 | 51 | 0 | 0 |
| 4 | 3 | 153-203 | 49 | 2 | 0 |
| 5 | 5 | 204-252 | 49 | 0 | 0 |

- REF rows: 2,033 (1,864 no_description, 169 no_spec_sheet; 2 url_note).
- Outcomes: found 1,820, page_only 197, not_found 16, unavailable 0.
- Filled for each gap:
  - description: 1,814/1,864.
  - spec sheet: 0/169 (each SKU's own row has an empty Documents cell, checked row by row).
- Other links: install guide 699 rows (4 of them are no_spec_sheet rows, counted as found), certificate 0 (listings appear only as text), image 2,017. The row's own Technical Data Sheet is also recorded on 1,224 no_description rows.
- not_found:
  - 14 rows sit on 2 stated URLs (pbb-hole-pattern, sbb-hole-pattern) that are not in sitemap.xml and return 404.
  - XGP2.5/2.55CM: no REF URL; closest code on the site is XGP3.25/3.255CM (ground-plates-0).
  - GRD58I: no REF URL; closest code is GRD58 (ground-rod-drivers). Not the exact SKU, so not used.
- page_only on no_description: 32 rows on 12 pages where the body holds only the title. GG12FB is not in its page table (description is family-level).
- Output: `06_run/output/gap2-results.csv`; rows built by `06_run/output/gap2-capture/build_results.py` (per-row Documents join, G4).

Top 3 gaps:
1. G4: per-SKU documents need a row join outside the engine (build_results.py).
2. G6: `/search/` is robots Disallow, so url_note rows can only be matched against captured family tables.
3. G2/G3 (unchanged): survey misses Drupal family pages; in replay a later step replaces an earlier one.
