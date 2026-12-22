# sample Lane A · Hubbell

2026-12-11 UTC. Stage 01 passed. Stage 02 produced a partial sitemap inventory and failed the gate. Stages 03–06 remain pending. Live work took about 4 minutes (15:15–15:19 UTC).

| Stage | Check | Rung and result |
|---|---|---|
| 01 Scope | [pass](01_scope/output/check.md) | HTTP with pack headers. 2 publisher robots files and 2 storefronts confirmed, with brand paths proved in the official directory. |
| 02 Discovery | [fail: Store sitemap HTTP 403, headless Playwright MCP denied at rung 2; scoped category discovery incomplete](02_discover/output/check.md) | Rung 1 primary US sitemap succeeded. Rung 2 Store attempt was denied. 626 product URLs and 153 category URLs recorded. Both sampled product URLs returned 200. |
| 03 Survey, 04 Playbook, 05 Check 12 | Pending | 02 gate closed. Existing recipe and playbook files predate this run. |
| 06 Links-only replay | Pending | 0 pages replayed. Matched rows and SKU, sheet, and image coverage are unavailable. |

## Reference reconciliation

The [discovery summary](02_discover/output/summary.json) accounts for all 1,042 unresolved rows in `runs/firm-sample/by-host/hubbell.com.json`. The 2,515-row snapshot also contains 458 verified and 1,015 not-a-product rows.

| Evidence at Stage 02 | REF rows |
|---|---:|
| Exact—product URLs listed by publisher (626 unique URLs) | 635 |
| Exact—category URLs listed by publisher (153 unique URLs) | 176 |
| US product-shaped REF URL absent from the scoped sitemap intersection | 159 |
| Other REF URLs without a confirmed product page | 23 |
| US equivalents needed for Canadian or Mexican source URLs | 40 |
| Store discovery blocked | 9 |
| **Total** | **1,042** |

- Both opened product pages printed a catalog SKU. Those two samples establish page type. Bulk SKU, spec-sheet, and image coverage still require replay. Redirect, SKU, and name reconciliation remain pending.
- **0 newly established product-and-sheet pairs.** All 1,042 rows remain unresolved. The sitemap results establish URL publication for 635 rows and category publication for 176 rows. Absence from the intersection leaves publication undetermined.
- Top gaps in [skill-gaps.md](skill-gaps.md) are the probe headers, missing scoped sitemap discovery in the engine, and headless MCP approval for Store and rendered listings.
- Resume at Stage 02 after headless Playwright MCP access is available. Start with the [Store sitemap](https://store.hubbell.com/sitemaps/sitemap_US.xml) and the 153 [published categories](02_discover/output/family-urls.txt).

- Commit status. The workspace files are saved locally. Git could not create `.git/index.lock` because `.git` is read-only in this environment.

## Dec 11 resume · 15:34–15:59 UTC

| Stage | Check | Rung and result |
|---|---|---|
| 01 Scope | [pass](01_scope/output/check.md) | Preserved the two scoped storefronts and the US English filter. |
| 02 Discovery | [fail](02_discover/output/check.md) | Existing HTTP sitemap discovery plus visible Playwright MCP, 1 isolated tab and 5 seconds between page loads. Confirmed 683 primary-site URLs for 702 of 1,042 REF rows. The Store sitemap returned 403 `AuthorizationFailure` in the browser. |
| 03 Survey and 04 Playbook | Pending | The 02 gate remains closed. No new recipe or playbook validated. |
| 05 Check 12 and 06 Links-only replay | Pending | 0 pages replayed. Replay match and coverage totals are unavailable. |

- **67 more REF rows matched a product URL.** In addition to 635 exact sitemap URL matches, 39 matched a publisher canonical URL, 20 matched an exact Catalog ID, 6 matched a unique product name within the scoped category, and 2 original product URLs were confirmed live. The [row comparison](02_discover/output/ref-comparison.json) accounts for all 1,042 rows.
- **340 REF rows lack a confirmed product URL.** 160 point to scoped categories without a confirmed product match, including one ambiguous name, 39 with additional cards beyond the first view, and 3 with status rechecks only. Another 107 product-shaped URLs and 24 other URLs remain unconfirmed. 40 need a US equivalent. 9 depend on the Store.
- **Discovery field evidence** includes 59 REF rows with an observed catalog SKU and 56 with an image URL. The sampled resource evidence yielded 0 spec-sheet links. None of the 1,042 rows has a newly confirmed product-and-sheet pair. Site-wide field coverage requires the gated replay. No assets were downloaded.
- **Store blocker.** The visible browser opened the Store home. Its full catalog points to the robots-disallowed `/search` path. The browser received an XML authorization error from the Store sitemap and the sampled product rendered a cannot-open-product message. Further Store requests were held under rule 3.4. None of the 9 Store IDs appeared in the published primary US sitemap.
- **Gaps and handoff.** The top three issues are Store publisher access, scroll-triggered category paging, and plain HTTP discovery returning an AWS WAF challenge. See [skill gaps](skill-gaps.md) and the [discovery summary](02_discover/output/summary.json). The 02 contract was usable for the ordered checks (4/5 quality, 4/5 usefulness). Its generic discovery command lacked scoped sitemap roots (2/5 quality, 2/5 usefulness for Hubbell). Visible Playwright produced the primary evidence and established the Store response (4/5 quality, 5/5 usefulness). The coordinator owns the commit per the updated brief.

## Primary-site replay under the updated brief

| Stage | Check | Evidence |
|---|---|---|
| 01 Scope | [pass](01_scope/output/check.md) | US English scope preserved. |
| 02 Discovery | [pass](02_discover/output/check.md) | 683 product URLs for 702 of 1,042 REF rows. Nine Store rows parked in [skill gaps](skill-gaps.md). |
| 03 Survey | [pass](03_survey/output/check.md) | HTTP survey of 30 product pages and visible-browser value checks. SKU 27/30, specification asset 8/30, image 30/30. |
| 04 Playbook | [pass](04_playbook/output/check.md) | HTML-only replay on four learned pages. Links recovered from the embedded page data. |
| 05 Check 12 | [pass](05_check_12/output/check.md) | 12/12 pages matched and 20/20 values agreed in browser spot checks. |
| 06 Links-only replay | [pass](06_run/output/check.md) | 675/683 URLs matched, with eight publisher 404s. Captured 578 more pages in the visible browser and replayed all 14 chunks from cache with zero live replay requests. |

### Stage 06 results

- **694 of 1,042 REF rows matched a live product.** The 702 discovery matches lost eight URLs to publisher 404s. The final SKU and name fallback found no additional uniquely attributable match within the replayed URL set. See the [row-level comparison](06_run/output/ref-comparison.json).
- **107 REF rows have a specification link without a SKU conflict.** This includes 71 product links and 36 family links. Five more links are held because Hubbell prints a different SKU from the REF. All recorded links still need document-level proof. This was a links-only replay, with no PDF downloads.
- **935 REF rows lack an unheld specification link.** This includes 582 live products without a collected link, 348 rows without a live confirmed page, and five rows with a SKU conflict. Within the 348, nine Store rows are parked and eight URLs returned 404. The remaining reasons are in the [summary](06_run/output/summary.json).
- **Coverage on 675 replayed URLs** was 644 SKU values, 96 specification links and 675 image URLs. On the 1,042 REF rows, the corresponding counts were 658, 112 and 694, including the five links held for SKU conflict.
- **Timing and recovery.** Stages 03–06 ran about 63 minutes (16:05–17:08 UTC). The HTTP robots check hit AWS WAF and the cache-fill pilot recovered 36 new pages. The visible browser then attempted 585 product URLs at five seconds per load. It imported 578 pages and encountered seven publisher 404s. One earlier HTTP 404 made eight total.

The top remaining pack gaps are [G9 for robots challenge handling, G8 for typed embedded links, and G5 for scroll-triggered listing discovery](skill-gaps.md). The Stage 03 survey correctly recognized the product pages but suggested shared documents (3/5 quality, 4/5 usefulness). The Stage 04–05 HTML-only playbook worked after the embedded-resource routes were added (4/5, 5/5). The Stage 06 chunk runner resumed from cache, though its robots challenge looked like a disallow on the first pass (3/5, 5/5). The coordinator owns the commit.

## Store

2026-12-11, rung 3. One tab with at least five seconds between page loads. [Store robots.txt](https://store.hubbell.com/robots.txt) returned HTTP 200 and allowed the nine `/product/` URLs. The disallowed `/search` path stayed closed.

**9/9 Store page shells captured, 0/9 exact SKU matches on a product page, 0/9 specification-sheet links.** Every shell returned HTTP 200 and displayed “Cannot currently open this product, please contact support.” The product lookups initiated by those pages returned HTTP 404. Eight response bodies explicitly reported the requested product as absent from the storefront. All nine REF rows remain unresolved.

| REF row | Expected SKU and Store page | Page / product status | Sheet link |
|---|---|---|---|
| 30035 | [558042](https://store.hubbell.com/product/558042) | 200 / 404 | None exposed |
| 30036 | [2553203](https://store.hubbell.com/product/2553203) | 200 / 404 | None exposed |
| 30037 | [2180600](https://store.hubbell.com/product/2180600) | 200 / 404 | None exposed |
| 30038 | [2180591](https://store.hubbell.com/product/2180591) | 200 / 404 | None exposed |
| 30039 | [556558](https://store.hubbell.com/product/556558) | 200 / 404 | None exposed |
| 30040 | [2553217](https://store.hubbell.com/product/2553217) | 200 / 404 | None exposed |
| 30041 | [2192146](https://store.hubbell.com/product/2192146) | 200 / 404 | None exposed |
| 30042 | [2192141](https://store.hubbell.com/product/2192141) | 200 / 404 | None exposed |
| 30043 | [2553194](https://store.hubbell.com/product/2553194) | 200 / 404 | None exposed |

The browser captures and row evidence (`runs/firm-sample/hubbell-store-rung3-evidence.json` unavailable locally) are in `runs/firm-sample/`. The Store pages exposed neither product identity fields nor product documents. No document was opened.

## sample gap run (fixed proxy)

2026-12-11, about 20:30-22:42 UTC (about 2 h 10 min). Rung 3, fixed proxy for the lead, then proxies 1, 2, 3 and 5 for split ranges (D9). REF = hubbell.com gap rows (`runs/firm-sample-gaps/by-host/hubbell.com.json` unavailable locally): 1,077 rows with no spec sheet and no description.

| Stage | Check | Note |
|---|---|---|
| 01 Scope | [pass](01_scope/output/check.md) | Unchanged |
| 02 Discover | [pass](02_discover/output/gap3-check.md) | 1,075 stated REF URLs (1,066 www + 9 Store); redirects followed by the browser |
| 04 Playbook | [pass](04_playbook/output/gap3-check.md) | Added `description`, `category_landing`, ISO certificates and the es-mx SKU label; earlier copy in `pre-gap-www.hubbell.com.json` |
| 05 Check 12 | [pass](05_check_12/output/gap3-check.md) | 12/12 unseen gap pages matched; [values](05_check_12/output/gap3-values.md) 14/14 ok |
| 06 Run | [pass 1051/1053](06_run/output/gap3-check.md) | 22 chunks from cache, 0 live replay requests |

**Results: [gap-results.csv](06_run/output/gap-results.csv), 1,077 rows** (identical copy: `gap3-results.csv`).

| Outcome | Rows |
|---|---|
| found | 344 (231 product pages, 113 category intros) |
| page_only | 711 (709 category pages with no intro, 1 category page captured without its heading, 1 terms page) |
| not_found | 13 (publisher 404 on the stated URL) |
| unavailable | 9 (Store rows: "Cannot currently open this product") |
| not_a_product | 0 (none in REF) |

- **Fields filled:** spec sheet 231, description 278 (165 products + 113 categories), install guide 54, certificate 10, image 231.
  - Every live product page (231/231) published a spec sheet.
  - 139 rows list EN + FR/ES variants.
  - 224 sheet file names contain the page's catalog number. The other 7 are series sheets (Hawke, Killark, ATR, AccelTex).
- **Category rows:** 822 of the 1,077 REF rows are Hubbell category URLs, not products. Category pages publish no sheet, install guide or certificate.
- **Redirects:** 92 rows. The stated `/p/<old id>` was followed to a new id; the final URL is in the evidence column.
- **Capture per browser:** 0 blocks, 0 captchas. AWS WAF 202 checks cleared on their own.

  | Browser | Pages |
  |---|---|
  | Lead, fixed proxy | 680 before the split, then lines 0-75 (75 cached + 1 404) |
  | Split-2, fixed proxy | 75/75 |
  | Split-3, fixed proxy | 75/75 |
  | Split-4, fixed proxy | 75/75 |
  | Split-5, fixed proxy | 75/75 (62 redirected) |

  Logs: [lead](06_run/output/gap3-capture.log) and `06_run/output/gap-capture/split-*/capture.log`.
- **Slips, logged in `gap3-capture.log`:**
  - 1 probe URL was composed by mistake. It returned 404 and was not used.
  - The 9 Store URLs were opened once more by a to-do list slip. They returned the same app shell and nothing was cached.
- **Top 3 gaps** ([skill-gaps](skill-gaps.md)):
  1. G13: engine `extract` keeps the first match only. Handled by `gap-capture/build_results.py`.
  2. G14: proxy bandwidth. Fixed with HTML-only capture, about 60 s to about 10 s per page.
  3. G15: 822 REF rows are category URLs. catalog should flag them or re-point them to SKUs.
- **Collision with the duplicate Codex run (20:30-21:31):** it wrote `gap-*` files that are not mine and were not used.
  - Its `06_run/output/gap-results.csv` (72 rows) was renamed to `gap-results.codex-2026-12-11.csv`.
  - Its other files were left as they were:
    - 01: `gap-check.md`
    - 02: `gap-ref-urls.txt` (overwrote mine), `gap-pilot-status.json`, `gap-unseen-*`, `gap-bulk-*`, `gap-product-urls.txt`, `gap-previous-cache-missing.txt`, `gap-browser/`
    - 03: `gap-*`
    - 04: `gap-www.hubbell.com.json`, `gap-learn-summary.json`, `gap-seen.txt`, `gap-check-12.txt`, `gap-check.md`
    - 05: `gap-*`
    - 06: `gap-batch-*`, `gap-replay-*`, `gap-url-status.json`, `gap-extracted.json`
    - `manufacturers/hubbell.com/runs/_cache/`
    - skill-gaps G10-G12
  - My files use the `gap3-` prefix.
  - That run also browsed the host at the same time as this one, so the host saw two browsers between 20:30 and 21:31.

## sample gap2 run (fixed proxy)

2026-12-12, about 00:50-02:15 UTC (about 1 h 25 min; capture 00:55-02:06). Rung 3: lead on fixed proxy, split ranges on proxies 1, 3, 4, 5 (D9). REF = hubbell.com gap2 rows (`runs/firm-sample-gaps2/by-host/hubbell.com.json` unavailable locally): 3,902 rows missing ONE field (2,359 `no_description`, 1,543 `no_spec_sheet`), 3,798 unique stated URLs, 0 `url_note` rows.

| Stage | Check | Note |
|---|---|---|
| 01 Scope | [pass](01_scope/output/check.md) | Unchanged |
| 02 Discover | [pass 3798/3798](02_discover/output/gap2-check.md) | 627 URLs already cached by earlier runs (reused); 3,171 captured (`gap2-ref-urls.txt`) |
| 04 Playbook | [pass (reused)](04_playbook/output/gap2-check.md) | No route added or changed |
| 05 Check 12 | [pass (reused)](05_check_12/output/gap2-check.md) | No re-proof needed (gap run proof 12/12 stands) |
| 06 Run | [pass 3713/3738](06_run/output/gap2-check.md) | 75 chunks from cache, 0 live replay requests |

**Results: [gap2-results.csv](06_run/output/gap2-results.csv), 3,902 rows** (`gap` column last). found = the row's missing field is now filled.

| Outcome | Rows | no_description | no_spec_sheet |
|---|---|---|---|
| found | 2,396 | 2,264 | 132 |
| page_only | 1,445 | 95 | 1,350 |
| not_found | 61 | 0 | 61 |
| unavailable / not_a_product | 0 | 0 | 0 |

- **Fields filled (all rows):** spec sheet 2,487, description 3,357, install guide 1,873, certificate 82, image 3,374.
  - `no_description` rows: description 2,264/2,359 (96%). The 95 left are product pages whose description route is empty or only repeats the name.
  - `no_spec_sheet` rows: spec sheet 132/1,543 (9%). The 1,350 page_only rows are live pages with no spec sheet published (G16): Burndy 277, Powerohm 195, Austdac 143, Premise Wiring 95, HPS 80, plus category pages.
- **not_found 61:** 60 stated URLs returned 404 (mostly retired Hubbell Power Systems `/p/` pages: line hose, bolts, FRP boxes/covers, split bolts) plus 1 cached 404.
- **Redirects:** 386 rows; the stated `/p/<old id>` went to a new id, final URL in the evidence column.
- **Capture per browser:** 0 blocks, 0 captchas, 0 403/429.

  | Browser | Range (gap2-ref-urls.txt) | Captured | 404 |
  |---|---|---|---|
  | Lead, fixed proxy | 0-634 | 576 | 59 |
  | Split-2, fixed proxy | 635-1268 | 634 | 0 |
  | Split-3, fixed proxy | 1269-1902 | 634 | 0 |
  | Split-4, fixed proxy | 1903-2536 | 634 | 0 |
  | Split-5, fixed proxy | 2537-3170 | 633 | 1 |
  | Earlier runs (cache) | - | 627 | - |

  Logs: [lead](06_run/output/gap2-capture/capture.log) and `06_run/output/gap2-capture/split-*/capture.log`.
- **Top 3 gaps** ([skill-gaps](skill-gaps.md)):
  1. G16: 1,350 `no_spec_sheet` rows point to pages where Hubbell publishes no sheet. catalog should mark them, not re-queue.
  2. G13 (still open): engine `extract` keeps the first match only; `gap2-capture/build_results.py` reads every typed link.
  3. 22 REF rows are corporate/market pages, not products (page_only).
