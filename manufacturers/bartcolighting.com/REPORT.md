# Report: bartcolighting.com (Bartco Lighting)

Filled from the stage outputs only; every number names the file it came from.

| Stage | check.md |
|---|---|
| 01_scope | pass: host confirmed (BHR300, BHR301, BSS210, BLT215, HL2-Y), bot tier open, robots open |
| 02_discover | pass: product-sitemap 121 + series sitemap 23 = 144 lines; /product/ and /product-downloads/ list 94 models, all in sitemap |
| 03_survey | pass: WordPress template (title = model, h1 = name, meta description, og:image, #specs, #downloads) |
| 04_playbook | pass: `06_run/output/lighting-capture/capture.js` (same-origin fetch, docs from #downloads) |
| 05_check_12 | pass: 12/12 200; certificate 0/12 -> not published |
| 06_run | pass: 144/144, 0 blocks, dupcheck GATE PASS |
| 07-09 | not run (lighting job stops at 06) |

## lighting run (fixed proxy, 2026-12-13)
- Browsers: p1 (lead: 0-77, hand-off 111-143), p3 (split-3: 78-110). Tier open, gap 2 s (split-3 2.5 s after one 90 s
  fetch timeout on line 85, retried 200), tabs 2 -> 6 on p1. Blocks 0. Time about 10 min (07:06-07:17 UTC).
- Products (`06_run/output/lighting-summary.json`): 144 pages = 121 model pages + 23 series pages; new 144, gaps filled 0
  (no catalog gap rows for this host). Outcomes: found 144.
- Models (`models.csv`): 121; 93 in the current /product/ listing across 22 series, 28 legacy sitemap-only pages
  (T5 fluorescent IPR/IEL/IST/MIT, BFL, CB, SK21-BI): live pages, kept.
- Fields filled (`lighting-results.csv`, of 144): name 144, image 144, description 143 (series Cove has none), spec sheet 121
  (every model page), IES 92, catalog/sell sheet 57, install guide 18, certificate 0 (not published).
- Sitemap vs listing: /product/ archive 94 model links, all in product-sitemap; sitemap adds 28 legacy pages + 1 placeholder
  (/more-models-coming-soon/, dropped). /product-downloads/ = same 94 models with every document
  (`02_discover/output/downloads-listing.json`: Documentation 288, Photometry 298, BIM 55, Installation Instructions 31).
- Document types: cut sheet (spec), integral driver info, sell sheet / Controls Capable postcard (catalog), photometry PDF + IES
  (some .ies.zip), Revit .rfa.zip (BIM), installation instructions (Bodhi, Swell, SK21, IPR-OCC; few series publish them).
- Variant pages: 0. URL keys repeated 0, shared with other hosts 0.
- Top gaps: 1) install guides published for 18/121 models only (ask the maker); 2) no certificates on site; 3) series Cove has no description.
