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

Lead, 2026-12-12 (started 00:55 UTC). Rung 3: playwright_proxy 4, server HTML from the navigation response, 10 s/page (robots Crawl-delay 10), 1 tab, 0 blocks so far.

| Stage | check.md |
|---|---|
| 01_scope | pass (origin https://mulberrymetal.com; 6229 REF rows, 1251 URLs, 663 no-URL rows: 652 by exact name, 11 via site search "30/50A") |
| 02_discover | pass 1251 urls (REF list) |
| 03_survey | pass (hand CSS routes, 7 fields 31/31; documents not published) |
| 04_playbook | pass (learned 5) |
| 05_check_12 | pass (12/12 all proven fields; values.md 12/12 ok) |

- Split hand-off: `02_discover/output/gap2-ref-urls.txt` = 1208 uncached URLs; 43 pages already cached (`gap2-cached-urls.txt`).
- Finding so far: no product page links a spec sheet / install / certificate document (43/43 pages); only a "Download and Print PDF" button -> `<page>?print=true` (HTML print view). Certification is text ("UL Listed", "c-UL-us").
- 01:27 UTC PAUSED (D9): range s2 (fixed proxy) got ERR_TUNNEL_CONNECTION_FAILED to mulberrymetal.com only, still there after 60 s; coordinator stopped all ranges. Lead range 0-241: 20/242 captured (res-000, res-001; 20 x 200, 0 blocks on fixed proxy); batch 002 (lines 20-29) cancelled mid-run, not saved, to be recaptured. Cool-down to 02:10 UTC, then resume alone: 1 browser, 1 tab, >= 10 s/page.
- 02:10-03:11 UTC resumed alone (fixed proxy, 1 tab, 10 s/page): lines 30-268 captured, all 200, 0 HTTP blocks. 03:11 UTC BLOCK: line 269 (https://mulberrymetal.com/shop/steel-box-covers/other-covers/utility-covers/utility-cover-appliance-switch-opening/) got a proxy network error (status 0, page stuck loading after the 60 s timeout) = host not answering; stopped at once per coordinator. Saved: 289/1208 lines of gap2-ref-urls.txt (lead 279 incl. lines 0-268, split-4 10) + 43 cached pages from 03/05.

## sample gap2 run (fixed proxy)

Solo finish, 2026-12-12 19:17-22:39 UTC (about 3 h 20 min). Rung 3: playwright_proxy 3, one browser, `capture.js` extractor
(server HTML from the navigation response), files in `06_run/output/gap2-capture/solo/` (res-*.json, progress.txt).
Partner solo2 (fixed proxy) took lines 900-1207 after the strict-tier change (rules 3.9): 308/308, 0 blocks, `gap2-capture/solo2/`.

- **Scope:** lines 270-641, 652-725, 736-899 of `02_discover/output/gap2-ref-urls.txt` (600 URLs; 900-1207 moved to solo2),
  plus lead line 269 (its earlier timeout) and 13 timeout retries. 0 pages that were already captured were loaded again.
- **Pace:** 10 s -> 5 s -> (2 s, cancelled by the strict-tier rule before saving) -> 5 s with earned tabs (1 -> up to 4,
  +1 per 30 clean pages, gap shared across tabs) -> 10 s after 3 timeouts in a row (60 s wait, robots.txt 200 in 1.3 s, so
  the host was answering) -> 5 s after 59/60 clean. Average about 15-30 s per page: the host answers slowly.
- **Loads:** 641 records written: 617 pages loaded + 23 pages replayed offline from the 03/05 cache (no load) + line 269.
  Status: all 200 in the end; 18 network timeouts (status 0), every one retried to 200. **0 blocks** (no 403/429/captcha).
- **url_note rows (663, no URL, no SKU):** page from `02_discover/output/gap2-nourl-map.csv` (652 by exact product name of a REF
  row with a stated URL, 11 by site search "30/50A"), each confirmed by the captured page h1 = product name: **663/663**.
  11 rows (site search "30/50A") match two pages with the same name and finish list; both are recorded in evidence as ambiguous.
- **Merge:** `gap2-capture/build_results.py` reads every record (03/05 samples, lead, split-3/4, solo, solo2), writes
  `06_run/output/gap2-results.csv` (6229 rows, gap column) and `06_run/output/gap2-summary.json`. 1251/1251 REF URLs have a 200 page.

| outcome | rows |
|---|---|
| found | 0 |
| page_only | 6229 |
| not_found | 0 |

| field (gap no_spec_sheet: all 6229 rows) | filled |
|---|---|
| spec sheet | 0 (no product page links a PDF; only the "Download and Print PDF" HTML print view `?print=true`, gap G3) |
| description | 6229 |
| install guide | 0 |
| certificate URL | 0 (certification is text on 5825 rows, e.g. "UL Listed, CSA Certified", noted in evidence) |
| image | 6229 |

- SKU evidence: 5106 rows SKU in the CAT. NO. table or CAT. NO. / UPC list; 6 rows (maxi blank wallplate 7x751) SKU not shown on
  the stated page (kept page_only, evidence says so); 663 url_note rows by name; the rest are .0-suffixed SKUs normalised.
  108 rows: stated URL redirects (data-com plates moved to painted-metal / metallic categories); product_url = the redirect target.
- **Top gaps:** G3 spec sheet = print view only (user decision open); G7 MCP 30 min idle limit on long batches; G6 host slow-down
  (timeouts) under sustained load.
- **Next step:** decide G3 (count `?print=true` as spec sheet or not), then the coordinator commits.
