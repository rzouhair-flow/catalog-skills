# Report: hewilliams.com (H.E. Williams, Inc.; pages on hew.com)

| Stage | check.md |
|---|---|
| 01_scope | pass: brand confirmed (AVX, S10, LLM), bot tier open, robots open except /qe/ |
| 02_discover | pass: sitemap 249 product pages vs 47 listing pages (248 shared, em-kit sitemap-only) |
| 03_survey | pass: JSON-LD Product + Downloads accordion; fetch HTML = loaded HTML |
| 04_playbook | pass: `06_run/output/lighting-capture/capture.js` |
| 05_check_12 | pass: 12/12, 0 blocks |
| 06_run | pass: 249/249, 0 blocks, dupcheck GATE PASS |
| 07-09 | not run (lighting job stops at 06) |

## lighting run (fixed proxy, lead; split-1 on fixed proxy), 2026-12-13
- Host: hewilliams.com serves the same site as hew.com (200, canonical + sitemap = hew.com); every URL key is on hew.com.
  Not in QUEUE.md or manufacturers/ under hew.com -> no MERGED. No by-host REF -> full-site discovery, all products new.
- Pages: 249 /products/<CODE> pages, each a product line. 0 models stated (none listed on product or listing pages).
- Capture: same-origin fetch() in the open hew.com tab, 2 s per browser, 6 tabs; lead lines 0-129 + 190-248 (hand-off),
  split-1 lines 130-189; 07:43-07:52 UTC, about 10 min; 0 blocks, 0 slow/429.
- Outcomes (`06_run/output/lighting-results.csv`): found 249, page_only 0, unavailable 0, not_found 0.
- Field coverage (of 249; `lighting-summary.json`): sku 249, name 249, description 249, image 249, spec sheet 248, install guide 246,
  catalog/brochure 211, IES 196, certificate 0.
- Products by category (JSON-LD breadcrumb): Indoor Recessed 48, Downlights 32, Egress 26, Cylinders 24, Surface 21, Poles 17,
  Wall Pack 14, Wall 13, Industrial 13, Suspended 11, Garage/Canopy 10, others 12 (Retrofit 5, Bollards 4, Cove 3, Area/Site 2,
  Floods 2, Step Lights 1, Strips 1, High Bay 1), uncategorized 1 (em-kit).
- Document types: spec sheets /specifications/*.pdf, install = instruction sheets /instruction/*.pdf, catalog = product guides
  /brochure/*.pdf, IES zips /ies/, Revit zips /revit/, generic tech guides (#tech-info), custom-color PDFs.
- Sitemap vs listing: 248 shared; listing-only = 9 listing pages (not products); sitemap-only = em-kit (kept).
- Top 3 gaps: (1) certificates not published (logo badges only: BAA, UL 924, Chicago Plenum, IK10), kept in products.csv
  evidence; (2) no install guide on EMER-LED, EXIT-EM-LED, em-kit; (3) em-kit page is a stub (no spec sheet, 21-char description).
- Feed: ask H.E. Williams for a product export (code, spec sheet, instruction sheet, IES URLs).
