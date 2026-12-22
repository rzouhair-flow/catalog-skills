# Report: halcolighting.com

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
| 01 | fail: browser needed | HTTP 405; visible MCP refused |
| 02 | fail: browser needed | Visible MCP refused |
| 03–06 | Gated by 01–02 | — |

- Discovery and stage 06 matches, URLs and SKU/spec_sheet/image coverage were unmeasured. REF contains two rows on two distinct URLs.
- Unresolved rows found with a sheet: 0/2. Both sample rows, 88054 and HAL16390, remain unassessed because site access could not be established.
- HTTP probes completed in about 3 seconds. Visible browser tool returned “MCP tool call requires approval, but approval policy is never.”
- Gaps: HTTP 405 prevents publisher and robots confirmation, and visible MCP requires unavailable approval.
- Git staging on sample-runs failed because .git is mounted read-only.
- Scorecard (quality/usefulness out of 5): 01–02 contracts 4/3 for identifying the fallback step, with HTTP 405 outside the listed signals; gate 5/5 for correct stage status; visible MCP 1/1 for unavailable approval.

## sample browser resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | fail: robots.txt returned HTTP 405 on both visible-browser attempts | 2 |
| 02 | fail: browser needed (prior check, gated by 01) | Prior HTTP 405 |
| 03–06 | Gated by 01 | — |

- The approved browser reached the publisher's Varnish edge, which returned error 54113 twice, about 11 seconds apart. The publisher's robots policy remained unavailable.
- 0/2 rows assessed on the publisher's product pages. SKU 88054 and HAL16390 remain unresolved. Discovery and stage 06 matched URLs and SKU, spec sheet and image coverage are unmeasured.
- Top gaps are the publisher edge refusing robots access, HTTP 405 missing from the explicit fallback signal list, and the lack of an A19 product-page sample while 01 is blocked. Scorecard (quality/usefulness out of 5) 01 contract 4/4, visible Playwright 5/4 for confirming the publisher's own refusal.

## sample rung 3 resume, 2026-12-11

| Stage | Check | Result |
|---|---|---|
| 01 | [pass](01_scope/output/check.md) | Robots and publisher homepage returned HTTP 200. |
| 02 | [pass 57 urls](02_discover/output/check.md) | 57 Halco A19 product URLs from the HTML sitemap. Both sample REF URLs matched exactly. |
| 03 | [pass](03_survey/output/check.md) | 25 cached samples. Corrected the orderable SKU and sheet routes. |
| 04 | [pass](04_playbook/output/check.md) | 4/4 learned pages replayed. |
| 05 | [pass](05_check_12/output/check.md) | 12/12 unseen pages matched. All 12 compared values agreed. |
| 06 | [pass 57/57](06_run/output/check.md) | 57/57 products replayed in 2 chunks with zero live requests. Both REF pages matched. |

- **Coverage.** 31 individual SKU pages, 26 family pages with 104 child entries, 57 images and 55 page-level specification links. All 104 child entries exposed a sheet URL. The replay retained links without opening the documents. See the [coverage summary](06_run/output/summary.json) and [catalog links](06_run/output/catalog-links.json).
- **88054.** The publisher printed Product ID 88054 and a 5000K title despite the old 4000K URL slug. The product page had an image and exposed no specification link. [Publisher page](https://www.halcolighting.com/p/halco-led-bulbs-reflectors-led-a19-lamp-15w-4000k-non-dimmable-120v-1500-lumen-15000-hours-cri-halco-88054.html)
- **HAL16390.** This publisher identifier refers to the family. Its public swatch data lists 88028, 88029, 88030 and 88031 as discontinued. The family has a published sheet URL and each child has a sheet URL. One of two REF rows has a family sheet link, and neither has a document-level verification. [Family page](https://www.halcolighting.com/p/halco-led-bulbs-reflectors-led-a19-lamp-9w-2700k-3000k-4000k-5000k-title-20-dimmable-120v-800-lumen-15000-hours-80cri-halco-multiple-skus.html) · [Family sheet link](https://www.halcolighting.com/media/generatedspecsheets/halco-product-spec-sheet-88028-88029-88030-88031.pdf) · [Row comparison](06_run/output/ref-comparison.json)
- **Timing and access.** The resume ran for about 14 minutes, ending at 17:54 UTC. Live loads used rung 3, one tab and at least five seconds between pages. The 57 product captures contained zero blocks. Query-string pagination stayed closed. [Capture log](06_run/output/capture.log)
- **Pack gaps and scorecard.** The top gaps were the query-string pagination, the survey's internal IDs, and the lack of an HTML-directory input for replay. Quality/usefulness out of five were 01 contract and gate 5/5, 02 contract 4/4, 03 survey 3/4, 04–05 HTML replay 4/5, and 06 cache import and chunk runner 4/5. [Skill gaps](skill-gaps.md)

## sample gap run (fixed proxy)

2026-12-11, 22:17-22:31 (about 14 min), playwright_proxy (CATALOG_PROXY_N=1), 1 tab, 5 s between loads. Blocks: 0 (105 captured + 3 already cached = 108/108 HTTP 200, 0 redirects; `06_run/output/capture.log`).

| stage | check.md |
|---|---|
| 01_scope | pass (unchanged) |
| 02_discover | pass 108 urls (gap scope: REF stated URLs; `gap-check.md`) |
| 03_survey | pass (gap re-check 20 unseen: sku 18/20, name/image/specs 20/20, spec_sheet 0/20; `gap-check.md`) |
| 04_playbook | pass (description, resources, install_guide, certificates routes added; 6 learned gap pages; `gap-check.md`) |
| 05_check_12 | pass (12/12 matched; gap fields 0/12, agree with pages; `gap-values.md` 6/6 ok) |
| 06_run | pass 108/108 (0 unmatched, 0 live requests) |

- REF rows: 108 (108 unique URLs, all `unresolved`).
- Outcomes: found 2, page_only 106, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 2, description 0, install guide 0, certificate 0 (image 90/108; 18 pages show only the site placeholder image, left empty).
- found: HAL16390 (family generated sheet `halco-product-spec-sheet-88028-88029-88030-88031.pdf`; all 4 children Discontinued) and 81016 (View Spec Sheet `LED_Smooth_PAR_Series`; Resources has brochure PAR30.pdf only).
- Why page_only: every other page carries the site's own `view-spec-sheet no-pdf` flag, an empty Resources tab and no description block; certifications appear only as spec-list text ("Energy Star Certified: No"). 5 rows (sku `multiple`) are configurable parents that print "Configure To See ID".
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps (full list in skill-gaps.md):
1. G9: Halco publishes no description, install guide or certificate links on these 108 pages; routes added to prove absence per page.
2. G7: `run_chunks.sh` cannot replay a second URL scope; ran its engine command into `gap-c###.json`.
3. G8: no engine writer for per-REF-row results; joined by URL by hand.

## sample gap2 run (fixed proxy)

2026-12-12, 16:16-16:40 UTC (about 25 min). LEAD on fixed proxy plus split agents 1, 2, 3 and 5, playwright_proxy, 1 tab each, 10 s between loads. Blocks: 0. NETERR (proxy-side network error) 5, all retried to HTTP 200.

| stage | check.md |
|---|---|
| 01-05 | pass (reused from the first gap run; no route changes, so no 05 re-proof) |
| 02_discover | pass 208 urls (`gap2-check.md`: 215 stated URLs, 13 already cached; url_note via sitemap.html, 7 candidates, 6 new) |
| 06_run | pass 221/221 (`gap2-check.md`; 0 unmatched, 0 live requests) |

Capture per split (lines of `gap2-ref-urls.txt`, 0-based):

| split | lines | pages | HTTP 200 | blocks |
|---|---|---|---|---|
| 1 | 0-41 | 42 | 42 | 0 |
| 2 | 42-83 | 42 | 42 | 0 |
| 3 | 84-124 | 41 | 41 | 0 |
| 4 (lead) | 125-166 | 42 | 42 (3 after NETERR retry) | 0 |
| 5 | 167-207 | 41 | 41 (2 after NETERR retry) | 0 |

- REF rows: 296 (no_description 251, no_spec_sheet 45; 21 url_note).
- Outcomes: found 9, page_only 272, not_found 15, unavailable 0.
- Filled for the missing field: no_spec_sheet rows got a spec sheet 3/45; no_description rows got a description 6/251.
- Also recorded: install guide 20, certificate 3, image 278 (site placeholder image left empty), description on 45/45 no_spec_sheet rows (already held).
- url_note (21): robots disallows query strings, so no site search was used. Sitemap.html title match gave 6 found (REF SKU empty, exact title: 55192 ballast x2, 84113-84114 high bay x2, 84314-84315 54W x2) and 15 not_found (REF SKU not on the title-matched page: 91010/91011 vs 55190, HID60/8x0/MV/LED vs 84030/84032, 55905/55907 vs 55901, 91003 vs 91005, 84302-84307/84313/84316 vs 84314/84315).
- Why page_only: 230 no_description pages have no description block (the site prints none for these items); 42 no_spec_sheet pages carry the `view-spec-sheet no-pdf` flag or show only a brochure.
- HAL##### REF SKUs (4) are the family codes printed on family pages; they were matched to the family-level sheet.

Top 3 gaps:
1. G9 (still open): Halco publishes descriptions on only 51 of 221 pages, so most no_description rows stay page_only.
2. G10: url_note rows that have no SKU are matched only by exact title (6 rows). A human should spot-check them before import.
3. G8 (still open): there is no engine writer for per-REF-row results; `gap2-capture/join_gap2.py` is a one-off.
