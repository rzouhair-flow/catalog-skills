# Report: finelite (www.finelite.com), ICM stages 01-05, 2026-12-10

## Stages (`gate.py --status`)

| Stage | check.md line 1 | time | rung |
|---|---|---|---|
| 01_scope | pass | ~1 min | browser (robots + home) |
| 02_discover | pass 114 urls | ~3 min | engine rung 1 = exit 2, 0 candidates (httpx 403); browser menu read |
| 03_survey | pass | ~17 min | engine rung 1 = 30/30 HTTP 403; 30 pages captured in browser -> cache -> `site_survey survey` (8 pages captured twice after a store tab vanished) |
| 04_playbook | pass | ~2 min | offline (cached pages); learn replay on 6 learned pages |
| 05_check_12 | pass | ~5 min | 12 pages captured in browser -> cache -> `site_playbook check --html-only` (0 network requests) |

Total ~27 min, ~46 browser page loads (15 s apart), 1 tab in an isolated context, closed at the end.

## Hosts and brands (01)
Finelite only, https://www.finelite.com ("A brand of" Legrand in footer). No catalog on this machine: no rows.csv.

## Field map (05 report.json, 12 unseen pages: 10 product, 2 collection)

| field | where / how read | check pages |
|---|---|---|
| sku | not published: configurable families, no code on any page; grammar only in tech sheet PDF | 0/12 (by design, G8) |
| name | `[data-paragraph=body_text] .field--name-field-text > h1:first-child` (h2 on HP-1 pages) | 12/12, values 12/12 ok |
| description | `[data-paragraph=body_text] p.intro` | 10/10 |
| category | not published (no breadcrumb) | 0/12 (by design) |
| image | hero `[data-paragraph=header_image_1600x600] img` src | 12/12 |
| spec_sheet | Downloads accordion, first section "Tech Sheet(s)", first row link (FL_*_TS.pdf) | 10/10 product, values 10/10 ok; all `linked_spec_sheet_unproven` (family sheets, links only) |
| installation | accordion 2nd section "Instructions"/"Installation", all PDFs | 10/10 |
| drawing_cad | all `.zip` in accordion (IES & Photometry, Cross Sections, Revit) | 10/10 |
| catalog | `a[href*=Brochure]` in accordion (Collateral) | 10/10 |
| children | collection pages only: tiles in `[data-paragraph=aesthetic_options_wrapper]` (kind listed) | 2/2 |
| specs, manual, certificate, sds, lifecycle, etim | not published on pages (specs only in tech sheet PDF) | - |

## Products found vs reference
114 product URLs (02 `product-urls.txt`) vs 112 in REF `nav-urls.txt`: REF is a strict subset; mine adds `/products/hp3` and `/products/hp3/standard/surface-mount`. Both include collection landing pages (~20 of 114 are collections, rest configurable product families). No sitemap.

## Skill scorecard (quality / usefulness, 1-5)

| contract or command | Q | U | why |
|---|---|---|---|
| 01_scope contract | 4 | 4 | clear; brand map needs a browser step with no command, fine for one brand |
| 02_discover contract | 2 | 3 | curl probe returns 200 while engine gets 403, so the block branch never fires (G1) |
| `scrape.py --discover-only` | 2 | 2 | exit 2 + 0 candidates with no HTTP status in summary.json |
| 03_survey contract | 3 | 4 | good checklist; "recipe exists" branch would reuse a 0-sample recipe (G2); sku line lacks not-published branch (G7) |
| `site_survey survey` | 3 | 4 | read cached browser pages well (name, catalog, installation); false-proven specs from megamenu (G4), missed "Download"-labelled tech sheets (G5) |
| 04_playbook contract | 4 | 4 | concise; `label` step semantics undocumented (G9) |
| `site_playbook check --html-only` | 4 | 5 | fully offline from cache, clean report, agent tasks carry instructions |
| 05_check_12 contract | 3 | 4 | value check useful; sku 11/12 rule wrong for configurable makers (G8) |
| `_tools/import_browser_pages.py` + browser dump | 3 | 5 | made rung 2 work end to end; manual 2-call-per-page loop, fragile storage (G3) |
| `catalog_skills.capacity` | 4 | 3 | quick grant; no host-level info |

## Top 3 gaps (full list: [skill-gaps.md](skill-gaps.md), G1-G10)
1. G1/G3: rung-1 detection and rung-2 replay are both hand-built: probe uses curl (200) while the engine's httpx gets 403 (fingerprint, not UA); no `--html-dir`, so pages travel browser -> window var -> JSON file -> cache import.
2. G4/G5: survey mis-scores Drupal/Bootstrap sites: megamenu read as 30/30 specs; tech sheets (link text "Download", type in accordion title) read as 0/30.
3. G7/G8: no "sku not published" path in 03 and 05 checks; configurable-only makers fail literally.

Next step: 06_run needs all 114 pages through the browser (~30 min at 15 s) or an engine `--html-dir`; decide before running.

## 06 run (2026-12-10)
- check.md: `pass 114/114`; matched 114/114 (96 product, 18 collection); unmatched.tsv 0; dead URLs (404) 0.
- Rung 2: 72 pages captured in the Playwright MCP browser (42 already cached from 02-05), own isolated context, closed after. 8 batches, all 200, 0 blocks/401/403/429. Capture 570 s wall (incl. imports) = 7.6 pages/min; replay 11 s from cache, 0 live requests.
- Tabs: 1 throughout (snippet loads serially with the shared 5 s gap, so extra tabs add no rate).
- Field coverage, all 114 pages: name 114, image 113 (miss: /products/acoustic collection), description 96, spec_sheet 96, installation 96, drawing_cad 95, catalog 93, children 18 (collections), sku 0 (`not published`, configurable families), category 0. On the 96 product pages: spec_sheet 96/96, catalog 93/96 (no brochure on hp4/accent-lighting, hp4/curved-sections, hpr-dm). spec_source `linked_spec_sheet_unproven` 96 (links only, G10).
- Gaps met: G11 (shared stash tab closed mid-batch, 10 captures lost once, snippet hardened here).

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 114 (0 in done-urls) -> 113 URL keys (`/products/hp3` redirects to `/products/hp3/standard`: merged). New products: 0 (no sitemap; 404-page megamenu = 115 links = 114 known + finder/collection/finishes).
- Playbook fix G12: collection pages print description (`p.intro`) and a Brochure link; both now mapped. Proved on 12 cached pages (`05_check_12/output/lighting/`, 0 live requests); replay on 55 cached pages, 0 live requests.
- Per field, before -> after: description 17 -> 0 (cache 8, browser 9); catalog 20 -> 5 (15 collection brochures); image 1 -> 1; spec_sheet 17 -> 17, install 17 -> 17 (collection landings: no Downloads, docs on child pages); sku 96 -> 96 (not published, configurable families).
- Browser: 13 pages, same-origin fetch, 1 tab, 15 s gap, 0 blocks, about 4 min. Files: `06_run/output/lighting-results.csv` (113 lines, dupcheck GATE PASS), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv`.
- Next: 07 links, 08 verify. Feed ask: part numbers exist only in tech sheet PDFs; ask Finelite for an ordering-code feed.
