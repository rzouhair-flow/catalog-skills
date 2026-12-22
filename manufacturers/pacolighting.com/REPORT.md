# Report: pacolighting.com (sample gap-fill, 2026-12-11)

| Stage | check.md | rung | time |
|---|---|---|---|
| 01_scope | pass | HTTP (home/robots once) + browser | ~5 min |
| 02_discover | pass 100 urls | browser (sitemap + listing; 103 REF redirect probes at 5 s) | ~15 min |
| 03_survey | pass flagged: sku series code | browser capture (100 pages, 5 s) + engine on cache | ~20 min (capture ~10) |
| 04_playbook | pass | cache | ~5 min |
| 05_check_12 | pass flagged: sku series | cache, 0 requests | ~2 min |
| 06_run | pass 100/100 | cache, 0 requests | ~1 min |

- Host https://www.pacolighting.com (LMPG brand); English default locale in scope, `/fr/` excluded. robots `*`: Crawl-delay 300 -> rung 2 for every page (engine caps delay at 15 s, G1). No block seen.
- URLs: sitemap-paco.xml 100 product ids = /products listing pages 1-4 (100 slugged URLs). REF 104 rows / 103 URLs: 97 URLs (98 rows) 302 to 96 current URLs; 5 dead (404: prtxl, psbl, rapp-am, rapp-am-25deg, rapp-am-asy); 1 non-product (custom-lighting-solutions). 4 site products not in REF (wsp, vp4, mdi4, mdi6).
- Field map (05 k/12): sku = series code h1 .u-mr-1 12/12; name h1 .u-mr-1 12/12; description .md-2-3 .content-wysiwyg 12/12; image og:image 12/12; specs #spectypes_web blocks 12/12; category #spectypes_web 'Types' 11/12; spec_sheet / installation / photometry (IES) from `.js-files-support[data-initial-data]` JSON 12/12 each; drawing_cad (Revit) 4/12; catalog (Brochures) 1/12; lifecycle ('NEW' tag) 1/12. Core 9/12 fields at >= 11/12.
- 06 coverage (100 pages): sku(series)/name/description/image/specs 100; spec_sheet 99; photometry 99; category 95; installation 90; drawing_cad 39; lifecycle 8; catalog 7. Unmatched 0.
- REF gained (98 matched rows): spec sheet 1 -> 97 (+96; storage.googleapis.com/paco-medias/.../products-<id>-specsheet-fullspecsheet-na-en-imperial.pdf); image 98; sku 0 -> 98 series codes (no orderable code published: configurator grammar only).
- Gaps (skill-gaps.md): G1 engine cannot honour Crawl-delay > 15; G2 no redirect-probe command; G3 browser capture stopgap (no --html-dir); G4 survey calls pages js_app_shell, misses data-initial-data doc JSON and category/specs; G5 survey check cannot run json_select routes.
- Next: 07 links on 06 chunks; orderable SKUs only via spec-sheet ordering grammar (configurable).

## lighting

Run `runs/lighting-gaps-2026-12-13`, gap lead, fixed proxy, 2026-12-13. No 01-05 reruns, no commit.

- **A. Gaps (93 rows: catalog 93, install 10, spec_sheet 1):** runs/_cache had 0 pacolighting pages (G6), so A ran on the 06 results plus a live check: 17 gap pages by same-origin fetch in the PROXY=4 browser (2 s gap, 0 blocks), evidence `06_run/output/lighting-capture/live-check-2026-12-13.json`.
  - Per field, missing before -> after: catalog 93 -> 82, install 10 -> 10, spec_sheet 1 -> 0 (pspe now publishes its full spec sheet).
  - Catalog: no 'Brochures' group on 17/17 live product pages (= 06 capture, 93/100): `not published` on product pages, stop early (rule 3.11). Filled 11 from `/library/catalogs` family brochures whose slug names the series (rapp-* 9, lgl, pucsw; G7, playbook pitfall added). Vektor / downlight / troffer / Prizz / segment guides not mapped (series not stated).
  - Install: no 'Installation Instructions' group on 10/10 live pages: `not published`.
- **B. New products:** sitemap.xml -> sitemap-paco.xml: 100 product ids = 02's 100, 0 new, 0 dropped (`02_discover/output/lighting-sitemap-2026-12-13.txt`, `lighting-new-urls.txt` empty).
- **C. Browse list:** `lighting-ref-urls.txt` empty (still-missing fields not published, 0 new): no splits. `lighting-capture/capture.js` + `drain.sh` saved for reuse.
- **Outputs:** `06_run/output/lighting-results.csv` (93 lines, one per URL key: found 12, page_only 81), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv` (82 rows), rebuild `06_run/output/lighting-replay/build.py`.
- **Variant pages:** 0 SKUs on several URLs.
- **Gate:** `dupcheck.py pacolighting.com`: 93 URL keys, 0 repeated, 0 shared, GATE PASS.
- **Browser:** 1 page load (home) + 23 same-origin fetches, 0 blocks.

DONE pacolighting.com: 93 products (new 0, gaps filled 12), 0 blocks
