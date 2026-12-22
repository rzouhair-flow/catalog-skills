# Report: led-llc.com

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
| 01 | fail: browser needed | HTTP 403; visible MCP refused |
| 02 | fail: browser needed | Visible MCP refused |
| 03–06 | Gated by 01–02 | — |

- Discovery and stage 06 matches, URLs and SKU/spec_sheet/image coverage were unmeasured. REF contains 7 rows on 2 distinct URLs.
- Unresolved rows found with a sheet: 0/6. LED-9210, LED-9003-5PK, LED-9003-10PK, LED-9009, LED-9015 and LED-9010 remain unassessed because of the access block.
- HTTP probes completed in about 3 seconds. The browser returned “MCP tool call requires approval, but approval policy is never.”
- Gaps: HTTP WAF prevents publisher and robots confirmation, and visible MCP requires unavailable approval.
- Git staging on sample-runs failed because .git is mounted read-only.
- Scorecard (quality/usefulness out of 5): 01–02 contracts 4/4 for explicit fallback; gate 5/5 for correct stage status; visible MCP 1/1 for unavailable approval.

## sample browser resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass | 2, robots bot check cleared without input and publisher homepage returned 200 |
| 02 | pass 2 urls | 2, publisher sitemap and both detail pages returned 200 |
| 03 | fail: scope contains 2 live product pages; the survey requires 25 | 2, offline survey of 2 browser captures recognized 2 products with 0 fetch failures |
| 04–06 | Gated by 03 | — |

- Discovery found both REF URLs, covering 7/7 REF rows by URL and exact printed code. The T5/T8 stock table lists LED-43T8-840B96-G3 with replacement LED-42T82P-840DE96-G4. The T5/T8 page supplies a family image (1/7 REF rows with a demonstrated page image) and no sheet link tied to the exact reference SKU.
- The UV-C ordering table contains all 6 unresolved SKUs. LED-9210 has one publisher-linked [spec-sheet candidate](https://assets.led-llc.com/spec-sheets/LED-9210_Spec_Sheet.pdf) in Technical Documents (needs_file). The PDF was unopened. LED-9003-5PK, LED-9003-10PK, LED-9009, LED-9015 and LED-9010 have empty Spec Sheets icon targets and no SKU-specific links on the inspected publisher pages. None of the six had a demonstrated product image link.
- Exact SKU 7/7, spec-sheet candidate 1/7, page image 1/7 on the mapping above. Stage 06 coverage unmeasured. Approximately 30 seconds of browser navigation including pacing, plus challenge clearance between calls. Offline survey under 1 second.
- Top gaps are the minimum sample for two scoped pages, empty PDF controls and repeated LED-9210 destination, and browser capture/import after the HTTP WAF. Scorecard (quality/usefulness out of 5) 01–02 contracts 4/5, visible Playwright 5/5, 03 engine 4/4 for correctly recognizing both product pages, 03 gate 2/2 for exhaustion of a smaller scope.

## sample family-page decision resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass (prior) | 2 |
| 02 | pass 2 urls (family page x2) | 2 |
| 03 | pass 2/2 family pages, exhaustive scoped survey | 2, cached HTML |
| 04 | pass 2/2 family pages, exhaustive learned and check sets | 2, cached HTML |
| 05 | pass 2/2 exhaustive family replay; 2 in scope, 0 unseen | 2, cached HTML |
| 06 | pass 2/2 | 2, cached HTML, 0 live replay requests |

- Both REF URLs matched, with 7/7 exact printed codes on their source pages. Stage 06 collected 7 UV-C ordering-table codes and 25 T5/T8 stock-table codes. The replay measured SKU and specs on 2/2 family pages, sheet candidate URLs on 2/2 and a family image on 1/2. At the REF-row level, there is a linked sheet candidate for 1/7 and a family image for 1/7.
- LED-9210 is the only unresolved SKU with a publisher-linked spec candidate. The other five UV-C SKUs have empty Spec Sheets hrefs and no exact document destination in the inspected HTML. The single previously verified T5/T8 reference code LED-43T8-840B96-G3 is printed in the stock table with a replacement note and has no exact sheet association in this replay. The family/model sheet links stay at the row or family level.
- Capture and recheck took about 20 seconds excluding review. The initial robots challenge cleared on its own. Both product URLs returned 200. Stage 06 replay took under one second.
- Top gaps are small-catalog gates, empty UV-C PDF controls, and the plain-text child export. The authoritative replay codes are in fields.sku and fields.children in caaa.json. The derived families.csv represents plain-text codes as URLs with blank code values. Scorecard (quality/usefulness out of 5) survey and check 4/4, playbook 4/4, chunk replay 5/5, flat family export 2/2.

## sample gap run (fixed proxy)

| Stage | gap-check.md | Rung |
|---|---|---|
| 01 | pass (prior) | 2 |
| 02 | pass 8 urls (family page x8) | 3, playwright_proxy, 8/8 200, 0 redirects |
| 03 | pass 8/8 family pages, exhaustive scoped survey | 3 |
| 04 | pass 8/8 family pages, exhaustive learned and check sets | cached HTML |
| 05 | pass 8/8 exhaustive family replay; 8 in scope, 0 unseen | cached HTML, exit 0 |
| 06 | pass 8/8 (`gap-run.json`, 0 unmatched) | split capture D9 + cached replay |

- REF rows: 46 on 8 family URLs. Outcomes: found 46, page_only 0, unavailable 0, not_found 0.
- Filled per field: spec sheet 23, description 46, install guide 20, certificate 0, image 39.
  - The description is each family page's own meta description: the site shows no visible description text. It is family-level, shared by every SKU on that page.
  - There are no certificate links on any of the 8 pages.
- Per split (pages / blocks): s1 lead fixed proxy 2/0 (frosted, lbe-taa), s2 fixed proxy 2/0, s3 fixed proxy 2/0, s4 fixed proxy 1/0, s5 fixed proxy 1/0.
- Sheet mapping (build_results.py): model-row prefix with rowspan inheritance, T8 TotalTube rows sharing one cell, a document file name naming the model, and the lbe-taa family note sheet.
- Still no sheet: 23 rows.
  - The table has no matching model row for LED-8065 (2), LBI MAX accessories (5), RP-B-WPT (3), LED-15T8/18U6/43T8 (6) and LED-9015-50K (1).
  - The UV-C table icons have empty hrefs for 6 of 7 rows; LED-9210 has a Technical Documents sheet.
- Time: about 25 min of lead work. The capture took about 1 min per range at a 5 s gap. Blocks: 0. The Azure WAF never challenged the browser.
- Top 3 gaps: G9 (sheets are per model row, so stock codes map by prefix only); description is family meta only (no visible text); G7 (8 pages cannot meet the 12-unseen check).
- Caveat: the LED-12T8 install guide filename names the DE36 variant. It is applied to the DE48 REF rows by the model row's shared cell.

## sample gap2 run (fixed proxy)

| Stage | check | Rung |
|---|---|---|
| 02 | pass 45 urls (family page x45); 7 more reused from the gap run (`gap2-check.md`) | 3, playwright_proxy, 0 redirects |
| 03-05 | reused gap-run playbook (family_table: description meta, install, certificates); no route added, no re-proof | - |
| 06 | pass 733/733 rows, 52/52 pages at 200 (`gap2-check.md`) | split capture D9 + merge `gap2-capture/build_results.py` |

- REF rows: 733 on 52 family URLs. Every row is `gap=no_description`, and none has a `url_note`. Outcomes: found 731, page_only 2, unavailable 0, not_found 0.
- Filled per field: description 731/733 (all `no_description`), spec sheet 446, install guide 284, certificate 0, image 708.
  - The 2 page_only rows are on ev-chargers. That page's meta description is just its name ("EV Chargers"), so it counts as no description.
- Pages per split (pages / blocks): lead fixed proxy 9/0, s1 9/0, s2 9/0, s4 9/0, s5 9/0, plus 7 reused from the first gap run.
  - s4 taa-fixture and s5 lbi-cove-lighting first came back st=0 because the page load timed out (not a block). Each one was retried once and returned 200.
- Time: about 20 min. Setup took about 5 min. Capture ran 16:08-16:23 UTC at a 10 s gap; each page took about 40 s on the slow proxy. The merge took under 1 min. Blocks: 0, and the WAF never challenged the browser.
- Top 3 gaps:
  - G10: the description route is meta only. 46/52 pages also show feature bullets in `#additional-information`, which are not routed.
  - G11: 116 REF rows have sku null, so the code is taken from the URL `#fragment`.
  - G9: sheets are per model row. 287 rows still have no sheet, mostly shoe-box-wall-pack-old 85, high-bay 60 and shoe-box-wall-pack 32.
