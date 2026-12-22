# Report: phd-mfg.com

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

2026-12-11, 22:40-22:58 (about 18 min), playwright_proxy (CATALOG_PROXY_N=1), 1 tab, 5 s between loads. Blocks: 0 (9/9 pages 200, 0 redirects; `06_run/output/capture.log`). New workspace (no earlier sample run).

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 8 urls (gap scope: REF stated URLs, browser rung 3 fixed proxy, all 200, no redirects; product-sitemap.xml is a WP error page) |
| 03_survey | pass (sample 8 = all REF pages in gap scope; contract minimum 25 not reachable, G2) |
| 04_playbook | pass (check list = 4 unseen pages: gap scope has only 8 REF pages, 4 learned; G3) |
| 05_check_12 | pass (4 unseen pages = all unseen in gap scope, G3); values.md 12/12 ok |
| 06_run | pass 8/8 |

- REF rows: 8 (8 unique URLs); page SKU (WooCommerce product_meta) = REF SKU 8/8.
- Outcomes: found 8, page_only 0, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 8, description 8, install guide 0, certificate 0 (image recorded 8/8).
- Spec sheets: one "View Data Sheet" PDF per page under /wp-content/uploads/ covering the figure numbers on it (e.g. 151151F_7-7-22.pdf).
- Certificates: not published as links; UL / cUL / FM approvals are text in the Approvals paragraph. No install guides.
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps (full list in skill-gaps.md):
1. G1: product-sitemap.xml returns a WordPress error page; full discovery needs category listings.
2. G2/G3: 8-page scope is below the survey (25) and check (12 unseen) minimums; ran on all pages.
3. G4: no engine writer for gap-results.csv; rows assembled from caaa.json.

Not updated: `_shared/known-sites.md`. Suggested row: www.phd-mfg.com | rung 3 browser ok, no block, robots 200 Crawl-Delay 3, product-sitemap.xml broken | WooCommerce + Elementor, one page per figure number, View Data Sheet PDF.

## sample gap2 run (fixed proxy)

2026-12-12 02:34 UTC, playwright_proxy (CATALOG_PROXY_N=3), 1 tab, 5 s between loads. **BLOCK: host stopped answering.**

- REF rows 1060 (no_description 1054, no_spec_sheet 6), 244 unique URLs; 2 cached by the gap run; capture list 242 (`02_discover/output/gap2-ref-urls.txt`, all list `gap2-all-urls.txt`).
- Playbook 04 from the gap run reused (no route change). Capture script `06_run/output/gap2-capture/capture.js` + `drain.sh` written.
- Test batch t00 (lines 0-2): line 0 sway-brace-pipe-attachment 200 (sku 010, description 1083 chars, 1 PDF); lines 1-2 (concrete-anchors, bevel-washer) page.goto timeout 60 s each, no status. Stopped per brief; no retry, no proxy switch.
- Coordinator (02:3x UTC): cool-down until 03:20 UTC, then resume alone, 1 tab, >= 10 s per page, from line 1. No page loaded during cool-down.
- Resume 2026-12-12 03:30 UTC (alone, 1 tab, GAP 10 s), batch 000 lines 1-12: 9 loaded, 6 opened 200 (lines 1-3, 5 ok; 6-7 200 MOVED: stated URL redirects /pipe-hangers-devices/seismic-bracing-pipe-hangers-devices/ -> /fire-protection-seismic/seismic-bracing/), 3 timeouts 60 s (line 4; lines 8-9 in a row). **BLOCK #2: timeout streak**, stopped; lines 10-12 not loaded. Captured so far: lines 0-3, 5-7 (7/242; 5 in cache, 2 moved not cached; + 2 cached by gap run). Resume point: line 4 (then 8-241).
- Parked by coordinator 03:31 UTC until after 09:00 UTC. Resume: `sh manufacturers/phd-mfg.com/06_run/output/gap2-capture/drain.sh build 001 4 4` first (line 4), then lines 8-241; 1 tab, GAP 10 s.

### sample gap2 finish (fixed proxy, solo)

2026-12-12 19:16-19:33 UTC (about 17 min), playwright_proxy (CATALOG_PROXY_N=2), one browser, 1 tab. Pace: GAP 10 s (batches 000-005), then 2 s from batch 006 (D11 / rules 3.1 update, never robots Crawl-delay). **Blocks: 0** (139/139 loads 200, 0 timeouts, 0 challenge pages). Progress `06_run/output/gap2-capture/solo/progress.txt`.

- Solo list: lines 93-102, 107-115, 128-157, 160-241 (131 URLs), plus the 8 lines earlier proxies left as timeout records (4, 8, 9, 104-106, 158-159; batch 010). All 139 loaded 200.
- Capture list complete: 242/242. Pages by source: solo 139, split-1 59, split-2 36, lead (fixed proxy) 7, split-3 1; + 2 URLs from the gap run cache.
- url_note rows: 0 in REF (no site search needed).
- Merge: `06_run/output/gap2-results.csv` (1060 rows, `gap` column last) + `gap2-summary.json`. Rows assembled from res-*.json (G4: no engine writer).

| outcome | rows |
|---|---|
| found | 1059 |
| page_only | 0 |
| not_found | 1 (fig 040 supporting-pipe-attachment-2: stated URL 404) |

- Filled per gap: no_description 1053/1054, no_spec_sheet 6/6.
- Filled per field: description 1059, spec sheet 1059, image 1059, install guide 0, certificate 0 (approvals are text only, no links).
- SKU evidence: page SKU = REF 297, REF SKU listed in the page's figure table 686, REF without SKU 6, **REF SKU not printed on page 70** (14 channel variants, e.g. 1101A/1102, on each of 5 rooftop-support-channel pages that the stated /channel/ URL redirects to; no cached HTML for moved pages, so only the description text was checked). Spot-check these 70 before import.
- Moved: 9 stated URLs redirect (seismic-bracing to /fire-protection-seismic/, 5 channel pages to /rooftop-supports/rooftop-support-channel/); product_url in the CSV = the final URL.

Top 3 gaps:
1. G4: no engine writer for gap2-results.csv (merge assembled from capture records).
2. Moved pages are not written to the cache (capture.js keeps only non-moved 200s), so the 70 channel-variant rows have no HTML evidence.
3. fixed proxy/4 timeouts (G6/G7) did not occur on fixed proxy, even at 2 s: the earlier blocks were a proxy-path problem, not site rate limiting.
