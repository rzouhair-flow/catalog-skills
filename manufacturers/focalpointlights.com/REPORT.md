# Report: focalpointlights.com (ICM stages 01-05, lighting-icm 2026-12-10)

| Stage | check.md (first words) | time | rung |
|---|---|---|---|
| 01_scope | pass | ~2 min | HTTP (curl 200 home/robots) |
| 02_discover | pass 227 urls | ~3 min | engine HTTP 403 (Pantheon) -> browser (isolated context, /products mega-menu) |
| 03_survey | pass (30 browser pages, recipe hand-corrected) | ~11 min | browser capture -> cache -> `site_survey survey` |
| 04_playbook | pass | ~3 min | cached pages (no new loads) |
| 05_check_12 | pass (12/12 core fields, values 12/12 ok) | ~4 min | 12 browser captures -> cache -> `site_playbook check --html-only` (0 live requests) |

Total ~19 min (22:22-22:41), 45 browser page loads (3 listing + 42 product), 1 tab, >=15 s apart, no bot check.

- **Host/brand** (`01_scope/output/scope.md`): https://www.focalpointlights.com; one brand, two lines (Architectural Lighting, Acoustic Solutions) on the same host. Footer says "Brand of Legrand" (brief said Signify). No baseline rows (catalog not reachable).
- **Products found vs REF**: 227 product URLs (`02_discover/output/product-urls.txt`) = REF 227; set difference empty. Pager `?page=1,2` adds none.

## Field map (05 `report.json`, 12 unseen pages)

| field | where / how read | k/12 | survey 30 |
|---|---|---|---|
| sku (order/series code) | `article.node--type-lighting-product p.catalog` under h1 | 12/12 | 30/30 |
| name | `h1` | 12/12 | 30/30 |
| family | `span.eyebrow--family a` ("<X> FAMILY", link to family page) | 12/12 | 30/30 |
| category | hidden `span.eyebrow` (Architectural Lighting / Acoustic Solutions) | 12/12 | 30/30 |
| image | first `.field--name-field-main-image img` | 12/12 | 30/30 |
| spec_sheet | Resources > Cut sheets `.resources.cut-sheets a.download` | 12/12 | 30/30 |
| installation | `.resources.installation-instructions a.download` | 12/12 | 30/30 |
| ies | `.resources.ies-files a.download` | 10/12 (absent on 2 acoustic) | 27/30 |
| bim (Revit) | `.resources.design-files a.download` | 11/12 | 27/30 |
| brochure | `.resources.brochures a.download` | 12/12 | 29/30 |
| acoustic_data | `.resources.acoustic-data a.download` | 3/12 (acoustic only) | 5/30 |
| specs | no spec table; Performance bullets only | 12/12 (text) | not published as table |
| children | not published: one page = one series code, configurable via cut sheet | - | - |

Value check (`05_check_12/output/values.md`): 12/12 ok. REF coverage (227 pages): ies 205 (90%), install 224, bim 190 (84%) - in line with 10/12, 11/12. REF also has `ordering_guide_urls` 42/227: no such section in my 42 pages; may be a section the 30+12 sample missed (follow-up).

## Skill scorecard (quality / usefulness, 1-5)

| item | Q | U | why |
|---|---|---|---|
| 01_scope contract | 4 | 4 | clear; footer proof easy |
| 02_discover contract | 2 | 3 | curl probe hides engine 403; check has no branch for browser-sourced list (G1, G5) |
| `scrape.py --discover-only` | 2 | 2 | 0 urls, no status in summary |
| 03_survey contract + checklist | 3 | 4 | good checklist; walk-through/blind check have no command (G3) |
| `site_survey survey` | 2 | 3 | name 30/30 only; missed sku/category/image/docs; false-proven specs = mega-menu (G2) |
| 04_playbook contract | 4 | 5 | Cree shape fit; checks crisp |
| 05_check_12 contract | 4 | 5 | clear pass bar, values.md catches identity |
| `site_playbook check --html-only` | 5 | 5 | replayed from cache in 2 s, 0 live requests, clear traces + agent tasks |
| `import_browser_pages.py` (G6 stopgap) | 4 | 5 | works; capture loop is the slow part (G4) |
| `gate.py` / `capacity` | 5 | 4 | simple, correct |

## Top 3 gaps (all in `skill-gaps.md`)
1. G2: `site_survey` misses section-labelled document lists, the `p.catalog` code and hidden category; marks the mega-menu as proven specs.
2. G1/G5: discovery and its probe use different clients (curl 200, httpx 403); 0 urls reads as "not blocked"; no place to record the browser-sourced URL list.
3. G4/G7: rung-2 capture is manual (stash, evaluate-to-file, import), ~25 s/page; snippet file must live under the project root.

**Next step:** 06_run over the remaining 185 pages needs them captured in the browser first (no `--html-dir`, G4): ~80 min at 1 tab.

## 06 run (2026-12-10)
- check.md: `pass 227/227`. Matched 227/227 URLs; dead URLs (404): 0; unmatched: 0 (no sample needed).
- Rung 2: 185 pages captured in Playwright MCP (isolated context, closed after), 42 already cached. 19 batches (18x10 + 5), 0 x 404, 0 blocks/401/403/429.
- Time: capture ~21 min (1270 s incl. 1 lost batch redone) = ~8.7 pages/min; replay 30 s, 5 chunks, 0 live requests.
- Tabs: 1 the whole run (GAP 5000 ms serial; snippet loads one page at a time so extra tabs add no throughput).
- Field coverage (all 227 pages, c*.json): sku 227, name 227, family 227, category 227, image 227, specs 227, spec_sheet 227 (linked, unproven), installation 224, brochure 223, ies 205, bim 193, acoustic_data 45 (acoustic products only).
- Gaps met: G8 (shared tab replaced mid-batch, batch recaptured), G9 (no persistent capture fn; snippet retyped per call), G10 (chunk names caaa not c###).
- Next: 07_links.

## lighting

Run `runs/lighting-gaps-2026-12-13`, gap lead, fixed proxy, 2026-12-13. No 01-05 reruns, no commit.

- **A. Cache (0 live requests):** playbook lacked `description` (G-lighting1: added = Design/Performance/Application bullets) and named catalog `brochure` (G-lighting2: renamed). 05 proof `05_check_12/output/lighting-check12.json`: 12/12 description + catalog, 0 requests. Replay on the 42 cached pages (`06_run/output/lighting-replay/gaa.json`). Only 42 of 227 pages from 2026-12-10 were in this machine's cache (G-lighting3), so 185 needed the browser.
  - Per field, missing before -> after: description 227 -> 0, catalog 227 -> 4, install 3 -> 3.
  - Still missing = **not published** (no such section on the live page): catalog on veer-1x4/2x2/2x4 and avenue-6; install on seem-2 pop-down (fsm2l-pd) and seem-sweep-2 recessed patterns/straights. `02_discover/output/lighting-still-missing.csv` (7 rows).
- **B. New products:** `/sitemap.xml` (Drupal simple_sitemap, 2 pages, 3,903 locs; not in robots.txt, G-lighting4) = 227 products = product-urls.txt: 0 new, 0 dropped.
- **C. Browser:** 185 pages by same-origin fetch() in the host tab (rule 3.11 cheap pages, fetched HTML = loaded page on 3 pages), 5 s gap, 1 tab. Lead p3: 100 pages; split-4 (p4) 45; split-5 (p5) 45 (5 overlap pages 92-96 captured by the lead before the hand-off; no page loaded twice into results). 0 blocks.
  - **D10:** proxies 1 and 2 refuse CONNECT to this host (ERR_TUNNEL_CONNECTION_FAILED; example.com fine): dropped for focalpointlights.com, 0 pages captured there.
- **Outputs:** `06_run/output/lighting-results.csv` (227 lines, one per URL key, all `found`), `lighting-summary.json`, rebuild `06_run/output/lighting-replay/build.py` (merges lighting-capture/ and every split-*/).
- **Variant pages:** 35 SKUs on several URLs (71 URLs, e.g. FLCY2 pendant vs surface mount); kept as is.
- **Gate:** `dupcheck.py focalpointlights.com`: 227 URL keys, 0 repeated, 0 shared, GATE PASS.

DONE focalpointlights.com: 227 products (new 0, gaps filled 450), 0 blocks
