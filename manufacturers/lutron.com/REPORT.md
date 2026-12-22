# Report: lutron.com (Lutron, US catalog /us/en/), lighting-icm 2026-12-10

## Stages
| Stage | check.md (line 1) | time | rung |
|---|---|---|---|
| 01_scope | pass | 22:21-22:23 (3 min) | browser (curl 403 on /us/en) |
| 02_discover | pass 2439 urls | 22:23-22:26 (3 min) | engine 0 urls (G1) -> browser sitemap |
| 03_survey | pass (rung 2) | 22:26-22:39 (13 min, 30 page captures) | engine 30/30 403 -> browser capture + import (G6) |
| 04_playbook | pass | 22:39-22:43 (4 min) | cached rung-2 HTML |
| 05_check_12 | fail: engine replay held by cooldown (G8/G9); rung-2 score 12/12 on all proven fields | 22:43-23:07 (12 captures + waiting on hold) | browser capture; engine blocked by its own 45-min hold |

## Hosts and brands (01_scope/output/scope.md)
www.lutron.com/us/en: Ketra, Lumaris, Rania, downlights/tape/lamps, Sivoia/Palladiom/Triathlon shades + drapery + blinds, controls (dimmers, switches, fan controls, sensors/timers, keypads/remotes, wall plates). Quantum, Vive, Athena, RadioRA 3, HomeWorks, Caseta, myRoom XC = system pages only (/controls/systems/). Ivalo: not linked on lutron.com/us/en menus (other host if any). No stored rows (catalog not reachable).

## Field map (route -> k/12 on check pages, 05/output/rung2-score-12.tsv; learn replay 30 pages in 04/output/learn-replay-30.json)
| field | where / how read | check 12 | learn 30 |
|---|---|---|---|
| sku | JSON-LD Product script, extract `"sku"` (uppercase code; = "Model #" on controls, image alt on keypads) | 12/12 (2 shade pages = config slug, not a part code) | 30/30 |
| name | JSON-LD Product `name` before `sku` (variant name with [code]) | 12/12 | 28/30 -> escaped-quote fix, regex 30/30 |
| image | `meta[property='og:image']` (assets.lutron.com/a/pdp/...) | 12/12 | 30/30 |
| specs | `div.tabular-view__row` text (Specifications & Documents tab, static HTML) | 12/12 (6-20 rows) | 30/30 |
| spec_sheet | `a.link-with-icon__link[aria-label^='Open Spec Sheet']` href | 12/12 | 30/30 |
| installation | `...[aria-label^='Open Install Guide']` | 8/12 | 19/30 |
| drawing_cad | `...[aria-label^='Open CAD File'], [aria-label^='Open BIM']` (Ketra only) | 2/12 | 5/30 |
| catalog | `...[aria-label^='Open Brochure'], [aria-label^='Open Selection Guide']` | 1/12 | 4/30 |
| category, manual, certificate, sds, lifecycle, etim | not published on product pages (0/30) | - | - |
| children | family = URL path without ?sku; each ?sku= page one variant (56 families) | - | - |
Values check (05/output/values.md): 12/12 rows ok on 3 pages.

## Products found vs reference
02_discover/output/product-urls.txt: 2,439 `?sku=` URLs (from /us/en/sitemap.xml, 2,727 locs), 56 families. Reference lutron-small/product-urls.txt: 2,439; identical set (comm: 0 differences). 79 window-treatments URLs have no part code.

## Skill scorecard (quality / usefulness, 1-5)
| item | Q | U | why |
|---|---|---|---|
| 01_scope contract | 4 | 4 | clear; brand proof via menu worked in browser |
| 02_discover contract | 3 | 4 | probe passed (curl 200) while engine got 0 urls: Check misses engine-only blocks (G1) |
| 03_survey contract | 3 | 4 | good checklist; stratified sample degenerate here (G3); blind check has no command (G5) |
| 04_playbook contract | 4 | 4 | check-12 rule solid; html-only jsonld caveat missing (G7) |
| 05_check_12 contract | 3 | 4 | value check useful; no path when engine is held by its own cooldown on cached pages (G8) |
| `scrape.py --discover-only` | 2 | 3 | 0 urls with no status reason |
| `site_survey survey` | 4 | 5 | from cache: right routes in 1 s; sample + specs-route split weak |
| `site_playbook check --html-only` | 3 | 5 | fast offline replay; jsonld fails html-only; robots 403 sets hold that blocks cached replay |
| `_tools/import_browser_pages.py` | 4 | 5 | made rung 2 usable for engine commands |
| `gate.py` | 4 | 4 | caught `pass.` formatting |

## Top 3 gaps (all in skill-gaps.md)
1. G8/G9: `--html-only` check fetches robots.txt live; engine 403 -> 45-min hold that stops even fully cached replays (05 blocked). Let import tool load robots.txt or skip live robots when cached.
2. G1: engine discovery returns 0 urls / exit 2 with no HTTP status while curl gets 200 (fingerprint block); 02 Check does not classify it as blocked.
3. G7: `jsonld` playbook steps fail under `--html-only` ("requires browser DOM"); use `read` + `extract` on the JSON-LD script.

## Next step
After 23:26:40 GMT re-run 05 step 3 (pages cached; expect exit 2 again from the robots 403 but 12 pages replayed, as in learn-replay-30), then 06.

## Update (coordinator)
05 re-run after engine fix for G8 (cooldown no longer blocks cached pages): `pass flagged: sku config slug on window-treatment pages`. Replay exit=0, 0 live requests.

## 06 run (2026-12-10/11, rung 2)
- check.md line 1: `pass 2439/2439`. matched 2,439 / 2,439 URLs; dead (404) 0; unmatched 0 (unmatched.tsv empty); 49/49 chunks, no `.stopped`.
- Capture: 23:34 -> 03:18 UTC (3 h 44 min) for 2,397 pages (42 cached from 03/05); 240 batches of 10 at 50 s each = 12 pages/min in-call, ~10.7 pages/min wall incl. save/import. 1 tab throughout (5 s GAP already met at 1 tab, G14). 0 blocks, 0 401/403/429, 0 non-product pages. Log: 06_run/output/capture.log. Own context closed after.
- Replay: `DELAY=0 sh _tools/run_chunks.sh` 03:18:21 -> 03:20:55 (2.5 min), 0 page/robots requests.
- Field coverage, all 2,439 pages (c*.json): sku 2439, name 2439, image 2439, specs 2439, spec_sheet 2405, installation 1916, drawing_cad 42, catalog 77. spec_source: linked_spec_sheet_unproven 2405, none 34. No duplicate URLs or SKUs.
- Caveat: 79 window-treatment pages have a config slug as sku, not a part code (flag from 05).
- Gaps met: G12 (reCAPTCHA v3 / drupal-settings `captcha` strings tripped the block regex on every real page; fixed in the snippet), G13 (per-call snippet echo; bulk mode with list + pending pages held in own context), G14 (tabs give no speed under a 5 s GAP).

## lighting

Run `runs/lighting-gaps-2026-12-13`, gap lead, fixed proxy, 2026-12-13. No 01-05 reruns, no commit.

- **A. Cache (0 live requests):** playbook had no `description` field (G15). Mapped it to the Overview paragraph; 05 proof 12/12, cache replay 42/42. Only 42 of 2,439 pages are cached here (G16).
  - Per field, missing before -> after cache: description 2439 -> 2397, catalog 2362 -> 2362, install 523 -> 523, spec_sheet 34 -> 34.
  - catalog / install / spec_sheet rows: 06 read the full page HTML for each of these, and the document was not listed. Per rule 3.11 (stop early) they are **not published**. The browse pass re-reads them for free while fetching description; no extra page loads.
- **B. New products:** robots + `/sitemap_index.xml` -> `/us/en/sitemap.xml` (browser; plain HTTP now 403, G18): 2,727 locs, 2,439 `?sku=`, **0 new, 0 dropped**. Snapshot: `02_discover/output/lighting-sitemap-2026-12-13.txt`. The other 21 product-path URLs are category/system landing pages. Ivalo and Lumaria: 0 URLs on lutron.com and not in catalog; out of scope for this host.
- **C. Browse (5 browsers, proxies 1-5, same-origin `fetch()`, 5 s gap, 1 tab):** `02_discover/output/lighting-ref-urls.txt` = 2,397 lines (description only). 1,462 real pages captured (fixed proxy: 383 lines 0-382, 0 blocks; splits 2-5 the rest), 0 duplicates.
  - **BLOCKED 04:36 UTC:** Incapsula challenge served as HTTP 200 (~1 KB) on proxies 2-5 at once (lines 772, 1242, 1674, 2190). The host was stopped on every range (D9), and fixed proxy stopped on the coordinator's order. 13 challenge records were flagged and not counted. `capture.js` now treats any 200 without JSON-LD Product + h1 as a block (G19). Bot tier set to **strict** in scope.md and known-sites.md.
  - 935 uncaptured lines: outcome `not_found`, evidence `blocked: Incapsula 2026-12-13 04:36, not retried`.
- **Per field, missing before -> after:** description 2439 -> 935 (cache 42, browser 1,462); catalog 2362 -> 2362, install 523 -> 523, spec_sheet 34 -> 34. These 3 are **not published**: 0 of the 1,462 re-read pages that lack them list one now.
- **Outputs:** `06_run/output/lighting-results.csv` (2,439 lines, one per `?sku=` page: found 1,504, not_found 935; `evidence` column), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv` (2,427 rows), `lighting-capture/merge.py` (rebuild), `runner.js` (bulk mode, G13).
- **Gate:** `dupcheck.py lutron.com` = **GATE FAIL**: 56 url keys, 50 "repeated", 0 shared. Its key drops `?sku=`, and on this host `?sku=` is the product (2,439 pages on 56 paths, 0 SKUs on 2+ URLs). Fix (G17): keep `sku=` in the key. My edit of the shared gate needs the user's approval.

DONE lutron.com: 2439 products (new 0, gaps filled 1504), 4 blocks, BLOCKED

### lighting resume 2026-12-13 05:40-06:25 UTC
- After the 45-min cool-down: fixed proxy (383-480) and fixed proxy (772-959) resumed at 1 tab, 10 s: 286 pages, 0 blocks.
- Proxies 3 and 4 got the Incapsula challenge again on their first page (lines 1242, 1679); all ranges stopped (D9), not retried from another proxy.
- Description gaps filled 1,504 -> 1,800; 639 lines stay uncaptured (blocked). dupcheck GATE PASS (2,439 keys, ?sku= kept).
