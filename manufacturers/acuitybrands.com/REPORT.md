# Report: acuitybrands.com (ICM stages 01-05, lighting-icm-2026-12-10)

Filled from stage outputs only. Rung: 1 blocked (403 Cloudflare, `02_discover/output/probe.txt`); every page step on rung 2 (Playwright MCP browser, own isolated context, 1 tab, >=15 s/page). Pages captured as rendered DOM, imported to cache with `_tools/import_browser_pages.py` (G6 stopgap), engine read cache. 0 live HTTP page requests by the engine (`05_check_12/output/report.json` page_and_robots_requests 0).

| Stage | check.md (first line) | time | rung |
|---|---|---|---|
| 01_scope | pass | ~2 min | browser |
| 02_discover | pass 3393 urls | ~2 min | HTTP probe 403 -> browser (sitemap.xml) |
| 03_survey | pass | ~13 min (30 page captures) | browser capture + engine on cache |
| 04_playbook | pass | ~2 min | offline (cached pages) |
| 05_check_12 | pass | ~5 min (12 captures) | browser capture + `--html-only` on cache |
| 06_run | pass 2224/2224 | ~3 h 33 min | visible browser capture and replay from cache |
| 07-08 | not run | | |

- **Hosts and brands** (`01_scope/output/scope.md`): origin https://www.acuitybrands.com. All 8 in-scope brands on this host as `/products/detail/<id>/<brand-seg>/`: lithonia-lighting 620, juno 841, holophane 266, hydrel 168, gotham-lighting 105, peerless 82, nlight 77, mark-architectural-lighting 67 (= 2,226 in-scope of 3,393). Out of scope (not fixtures): distech-controls 95, atrius 3, ke2-therm 43; drivers/emergency/controls brands (iota, eldoled, quicktronic, power-sentry, sensorswitch, fresco, dark-to-light, pathway) noted. Brands also have own subdomains (lithonia.acuitybrands.com ...; Peerless: peerlesslighting.com).
- **Products found vs reference** (`02_discover/output/`): own sitemap read = 3,393 detail + 118 family = 3,511, identical set to `<REF>` (comm diff 0). I split the 118 /products/family/ pages to `family-urls.txt` (marketing landings that redirect to brand subdomains), so `product-urls.txt` = 3,393.
- **Page model:** every detail page is a configurable SERIES page; "sku" = the Series row (prefix, sometimes several, e.g. `EVO6SQ, EVO6SQSH`), not a full catalog number. Full numbers: configurator (BUILD CAT. #) or login-gated "View Stocked Products".

## Field map (05 check pages, `05_check_12/output/report.json`)

| Field | Where / how read | k/12 |
|---|---|---|
| name | `h1` | 12/12 |
| sku | `table.specifications-table` row "Series" (td last) | 12/12 (3/3 value-checked ok) |
| category | specs row "Product Type" (breadcrumb has none) | 12/12 |
| image | `img.pdp-gallery-image@data-src` (og:image = brand logo) | 12/12 |
| specs | `table.specifications-table tr` label+value text | 12/12 |
| spec_sheet | `a.document-link[href$='DOC_Type=SPEC_SHEET']` (/api/... robots-disallowed: link only) | 12/12 (3/3 ok) |
| installation | `DOC_Type=Installation_Instruction_Sheets` | 12/12 (25/30 in survey) |
| catalog | `DOC_Type=Brochures` / `Sell_Sheet` | 7/12 |
| sds | `DOC_Type=Material_Safety_Data_Sheet` | 2/12 |
| drawing_cad | `DOC_Type=CAD/2D_Model/Revit_Model/Riser_Model`; IES/BIM only in JS widget | 1/12 |
| manual | `DOC_Type=User_Manual` | 0/12 (5/30 survey; absent on these pages, confirmed) |
| children, lifecycle, certificate, etim | not published (login-gated stock list / configurator; no status; no cert docs; no ETIM) | - |

## Skill scorecard (quality / usefulness, 1-5)

| Item | Q | U | Why |
|---|---|---|---|
| 01_scope contract | 4 | 4 | clear; silent on brand-subdomain vs parent host (G2) |
| 02_discover contract | 4 | 4 | good block ladder; no rung-2 engine path, no family/brand filter (G3-G5) |
| 03_survey contract | 3 | 4 | checklist good; "open 3 pages" check caught nothing the survey got wrong elsewhere |
| 04_playbook contract | 4 | 4 | tight checks; step vocabulary not in reference (G10) |
| 05_check_12 contract | 5 | 5 | value check + absent-field reasoning worked cleanly |
| `scrape.py --discover-only` | 2 | 2 | 403 = 0 URLs, cannot take a browser sitemap |
| `site_survey survey` | 2 | 3 | sample/fetch via cache fine; 4 of 6 "proven"/key routes wrong or missed (G7, G8) |
| `site_playbook check --html-only` | 5 | 5 | deterministic, 0 requests on cache, clear traces/agent tasks |
| `_tools/gate.py` | 5 | 4 | simple, correct |
| `capacity` | 4 | 3 | granted; ignores shared-MCP-browser reality |
| `import_browser_pages.py` (stopgap) | 4 | 5 | made rung-2 replay possible |

## Top 3 gaps (all in `skill-gaps.md`)
1. G8: `site_survey` marks wrong routes proven (og:image = brand logo, breadcrumb without category, docs table as specs) and misses the label/value spec table and Series row.
2. G3/G6: no engine path for rung-2 pages (discovery from a browser-read sitemap, `--html-dir` for captured HTML).
3. G7: `stratified()` degenerates on id-in-path URLs (sample = first 30 lines), so a survey would cover 3 of 8 brands.

**Planning note from stages 01–05:** 06_run needs all 2,226 in-scope (or 3,393) pages captured in the browser first (~15 s/page = 9-14 h at 1 tab) since plain HTTP is 403; decide scope filter (G5) before that. Docs are robots-disallowed /api/ links (G12): links only.

## 06 run (previous attempt)

`fail: playwright_visible profile already in use after 3 attempts`

- The discovery filter kept 2,226 URLs for the eight requested brands. It dropped 657 URLs from brands marked out of scope in stage 01 and 510 URLs from incidental brands. The 118 family and landing URLs were already listed in `02_discover/output/family-urls.txt`. The counts are in `02_discover/output/probe.txt`.
- The engine cache already held 42 of 2,226 product pages. The visible browser server returned “Browser is already in use” on all three attempts to start capture. It opened zero Acuity tabs and attempted zero product pages for this run. Capture time and pages per minute are unavailable. There were no site blocks observed at rung 2.
- Replay did not start. Matches, confirmed 404s, unmatched causes, and per-field coverage are unmeasured.
- G6 and G13 document the browser cache prerequisite. G14 records the profile conflict that stopped capture.

## 06 run

`pass 2224/2224`

- The eight-brand scope contained 2,226 URLs. The replay matched all 2,224 live product URLs across 45 of 45 chunks. It made zero live page or robots requests. `unmatched.tsv` is empty, so there were no unmatched pages to sample.
- Two URLs returned HTTP 404 and were excluded from replay. Both were Lithonia Lighting pages, Optimax Glare Control 9 Aperture and Lensed Metal Sides. [Dead URLs](06_run/output/dead-urls.txt)
- Capture took approximately 3 h 30 min at 10.4 page attempts per minute. The visible browser returned 2,182 HTTP 200 responses and two 404s, with zero rung-2 blocks. The replay reused another 42 cached pages and took 3 min 4 s.
- Batches 1–3 used one, two, and three tabs respectively, and batches 4–67 used four. After the session restart, batches 68–70 used one, two, and three tabs respectively, and batches 71–219 used four. Each tab increase followed ten clean pages at the preceding count. [Capture log](06_run/output/capture.log)
- G6 and G13 cover browser imports and cache reuse. The isolated visible browser resolved the G14 profile conflict. G15 records the writable uv cache override, G16 the session restart and cache-based recovery, and G17 the handling of confirmed 404s at replay. [Skill gaps](skill-gaps.md)

| Field | Coverage across 2,224 replayed pages |
|---|---:|
| name | 2,224/2,224 |
| sku | 2,224/2,224 |
| category | 2,221/2,224 |
| image | 2,224/2,224 |
| specs | 2,224/2,224 |
| spec_sheet | 2,137/2,224 |
| installation | 1,662/2,224 |
| catalog | 1,369/2,224 |
| sds | 229/2,224 |
| drawing_cad | 108/2,224 |
| manual | 59/2,224 |

## lighting

Run `runs/lighting-gaps-2026-12-13`, gap lead, fixed proxy, 2026-12-13. No 01-05 reruns, no commit.

- **QUEUE: MERGED** holophane.acuitybrands.com: the root does not redirect (stays on the subdomain), but its product detail pages mirror www ones under the same id, and each one's `canonical`/`og:url` = `https://www.acuitybrands.com/products/detail/<id>/holophane/...`. 5 of 5 ids on the high-mast listing are already in `product-urls.txt` (the 5th, 2198321, is the Visual design software, not a fixture). Not scraped separately.
- **A. Cache (0 live requests, 9 chunks):** the playbook had no `description` field. Mapped it to the Overview box (`.tabs__section__overview .show-more-section-body`), and added `DOC_Type=Catalogs` to catalog. 05 proof: 12 of 12 (`05_check_12/output/lighting-check12-description.json`). Gaps G18-G21 are in skill-gaps.md.
  - Per field, missing before -> after: description 2224 -> 312, catalog 855 -> 851, install 558 -> 558, spec_sheet 87 -> 87.
  - Of the 312 descriptions still missing, 262 are a discontinued notice only (a lifecycle signal, recorded as `no (discontinued notice only)`) and 50 pages have no Overview text.
  - Spec, install and catalog are **not published**. In the cache, 0 of the gap pages carry an own-id document of the missing type, and a live spot check on 12 pages (4 per field, spread over brands) agreed 12 of 12, with 0 blocks. Per rule 3.11 (stop early) there is no browse pass, and `lighting-ref-urls.txt` is empty.
- **B. New products:** the current `/sitemap.xml` (the only sitemap in robots; 4,084 locs, 3,393 detail) diffs to 0 new and 0 dropped URLs for the 8 in-scope brands. Snapshot: `02_discover/output/lighting-sitemap-2026-12-13.txt`. `lighting-new-urls.txt` is empty.
- **Outputs:** `06_run/output/lighting-results.csv` (2,224 lines, one per URL key: found 1,913, not_found 311), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv` (1,081 rows), and a rebuild script at `06_run/output/lighting-replay/build.py`.
- **Variant pages:** 157 SKUs sit on more than one URL (451 URLs). They were kept, not merged.
- **Gate:** `dupcheck.py acuitybrands.com` returned 2,224 URL keys, 0 repeated, 0 shared, GATE PASS.
- **Browser:** 17 page loads (3 holophane, 2 robots/sitemap, 12 spot checks), 0 blocks. Document links under `/api/*` were recorded and never fetched.

DONE acuitybrands.com: 2224 products (new 0, gaps filled 1916), 0 blocks
