# Report: geararcsafety.com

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

## sample gap-fill, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass | HTTP |
| 02 | pass 4 urls | HTTP |
| 03 | fail: survey recognized 0 product pages; the scoped catalog has 4 detail pages, below the 25-page gate | HTTP |
| 04–06 | Gated by 03 | — |

- 02 found all four REF URLs and manual ordering-table inspection matched all 12 rows by URL and exact SKU. All four URLs returned 200. Field coverage on the REF detail pages: SKU 12/12; dedicated spec sheet 0/12; CSS graphics cover 12/12 at the product or shared family level. The Hook and Probe page uses the shared `probe_set-1sm.jpg` graphic.
- 06 matches/URLs and playbook field coverage are unmeasured. Roughly 5 seconds for scope, 30 seconds for discovery and page checks, and 20 seconds for survey and linked-resource inspection.
- Both unresolved products are published on https://www.geararcsafety.com/gear_pubj_035.htm. SKU 40117 is the 7-inch 90 Degree Bend Point, and SKU 40120 is the 4 PCS Hook and Probe Set. Neither row has a dedicated sheet link. The linked Resources page publishes general resources. The homepage links to the [2020 full catalog](https://www.geararcsafety.com/2020_gear_arc_cat.pdf), a `needs_file` candidate. Its contents were outside the links-only run, so 0/2 have a confirmed sheet and both remain unresolved for that field.
- Top gaps are legacy ordering tables missed by the classifier, the fixed 25-page minimum for four scoped detail pages, and CSS background images outside the HTML image route.
- Git staging on sample-runs failed because .git is mounted read-only.
- Scorecard (quality/usefulness out of 5): 01–02 contracts 4/5 for scope and detail checks; gate 5/5 for enforcing ordering; discovery 5/5 for finding the four scoped pages; 03 contract 2/2 for the fixed minimum; survey 2/2 for missing explicit ordering tables.

## sample resume from stage 03, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass (prior) | 1 |
| 02 | pass 4 urls (prior) | 1 |
| 03 | fail: scope contains 4 live product pages; the survey requires 25 and recognized 0 | 1 |
| 04–06 | Gated by 03 | — |

- Reran the survey on all four discovered detail pages. All four loaded without fetch failures. Hand-written CSS checks reached SKU, description and category on all four pages. The four scoped detail URLs exhaust the survey pool, so the manual check used the same pages. The HTTP survey and offline check took about 9 seconds.
- Discovery matched 4/4 REF URLs and all 12 REF rows by exact order code. Dedicated sheet coverage is 0/12, with 12/12 mapped to product or shared family graphics in linked stylesheets per the earlier inspection. Stage 06 coverage remains unmeasured.
- SKU 40117 (7-inch 90 Degree Bend Point) and SKU 40120 (4 PCS Hook and Probe Set) are both printed on the [Hook and Probes page](https://www.geararcsafety.com/gear_pubj_035.htm). The page has no dedicated spec-sheet link for either. The publisher's [2020 full catalog](https://www.geararcsafety.com/2020_gear_arc_cat.pdf) remains a needs_file candidate for both. No files were opened.
- Top gaps are the classifier missing legacy ordering tables, the minimum sample size for a four-page scope and images in linked CSS. Scorecard (quality/usefulness out of 5) 03 contract 2/2, automatic survey 2/2, hand-written route check 5/4 for reaching codes and descriptions.

## sample family-page decision resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass (prior) | 1 |
| 02 | pass 4 urls (family page x4) | 1 |
| 03 | pass 4/4 family pages, exhaustive scoped survey | 1, fetched detail HTML |
| 04 | pass 4/4 family pages, exhaustive learned and check sets | 1, cached HTML |
| 05 | pass 4/4 exhaustive family replay; 4 in scope, 0 unseen | 1, cached HTML and stylesheet checks |
| 06 | pass 4/4 | 1, cached HTML, 0 live replay requests |

- All four REF URLs matched and the ordering-table children matched 12/12 exact REF codes. Stage 06 captured name, SKU and specs on 4/4 family pages and dedicated sheet URLs on 0/4. The replay captured stylesheet hrefs on 4/4 pages. Reading those declarations separately confirmed 12/12 REF rows have a product or shared family image. The 05 values log records the asset references.
- Both unresolved products, 40117 and 40120, remain published in the Hook & Probes ordering table. Neither has a dedicated sheet link. The shared full catalog remains a needs_file candidate for both. The shared family photo is identified as probe_set-1sm.jpg. No PDF or image contents were opened.
- The HTTP survey and stylesheet checks took about 17 seconds at the two-second pace. The full replay took under one second from cache. The top gaps are the small-catalog survey defaults, external CSS-only image URLs and the plain-text child export. The exact codes are in fields.children and fields.sku in caaa.json. Scorecard (quality/usefulness out of 5) automatic survey 2/2, manual route check 5/4, playbook 4/4, chunk replay 5/5, flat family export 2/2.

## sample gap run (fixed proxy)

| Stage | gap-check.md |
|---|---|
| 02 | pass 37 urls (REF stated family pages; 0 redirects, 37/37 200 in the proxy browser) |
| 03 | pass flagged: 37/37 REF family pages; automatic survey sample 0 (G1 again), routes proven by hand in 04 and 05 |
| 04 | pass 12 unseen REF family pages selected; 2 variants replayed 8/8 learned pages |
| 05 | pass 12/12 unseen: name, sku, description 12/12; gap-values.md 12/12 ok |
| 06 | pass 37/37, 0 unmatched |

- Rung 3: playwright_proxy (fixed proxy), 1 tab, 5 s between loads, 38 pages (37 REF + Resources), 0 blocks, 0 captchas. Plain HTTP for robots.txt (200, empty) and sitemap.xml (404) only.
- REF rows: 1,024 on 37 family URLs (all `unresolved`). Outcomes: found 1,023, page_only 1 (29639: code printed only as a photo caption with no text), unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 0, description 1,017, install guide 0, certificate 0, image 62 (code-specific photos; REF had no image on 779 rows).
- No product page links any document. The only PDFs on the site are on the Resources page: general NFPA 70E/OSHA material and fabric laundering guides. None is product-specific, so none was assigned to a row.
- Descriptions come from the ordering-table row or the size-matrix column and row labels on the family page (e.g. "Arc Flash Protection Kits: Coveralls/wGloves, Small"). Pages: gap-page-extract.json; results: 06_run/output/gap-results.csv.
- Time: about 10 min of browser capture plus build and checks. Blocks: none.
- Top 3 gaps: G7 size-matrix descriptions need column/row pairing (no engine mode); G8 photos are CSS backgrounds next to captions (HTML-only replay cannot see them); G6 run_chunks.sh cannot take a gap URL list or prefix.

## sample gap2 run (fixed proxy)

Small-sites lead, 2026-12-12 18:14-18:17 UTC (about 3 min). Rung 3: playwright_proxy visible browser, 1 tab, >= 10 s between loads.

| Stage | Result |
|---|---|
| 01-05 | reused from the first gap run (playbook unchanged, no new routes, so no 12-page re-prove) |
| 02_discover | `gap2-ref-urls.txt`: 11 unique REF family URLs (1 already captured in the first run, reloaded once in the batch) |
| 06_run | 11/11 loaded, all 200; results from `gap2-capture/res-000.json` |

- REF rows: 48 (no_spec_sheet 48). Output: `06_run/output/gap2-results.csv` (48 lines + header, last column `gap`), `06_run/output/gap2-summary.json`.
- Outcomes: found 0, page_only 48, unavailable 0, not_found 0. Filled: spec sheet 0/48; install guide 0, certificate 0.
- Why: 0 document links on all 11 family pages (same finding as the first gap run: the site publishes no product PDFs).
- Blocks: 0.
- Top gap: the REF gap is real but unfillable from this site; mark these spec sheets "not published" upstream.
