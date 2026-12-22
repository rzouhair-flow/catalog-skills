# Report: we-ef.com (WE-EF, US catalog)

| Stage | check.md |
|---|---|
| 01_scope | pass (bot tier open: Cloudflare, no challenge; /us region) |
| 02_discover | pass (285 URL keys: 97 listing + 188 sibling families) |
| 03_survey / 04_playbook | pass (API capture: family + items JSON, page fields from 02) |
| 05_check_12 | pass (12/12, 203 parts) |
| 06_run | pass (285/285 captured, 0 blocks) |
| 07-09 | not run (lighting job) |

## lighting run (fixed proxy lead + split-5 on fixed proxy), 2026-12-13
- Discovery: /us/sitemap.xml has 0 product URLs (16 lines: category pages). 11 category listings -> 97 pages; "Choose a family"
  sibling links on each page -> +188; 287 fetches, 2 space/%20 pairs -> 285 URL keys. Listing vs sitemap: 97 vs 0.
- Products by category (products.csv): projectors 84, ingrounds 39, pole-mounted 38, wall-surface 32, ceiling 31, bollards 23,
  rail66 13, wall-recessed 11, catenary 5, poles 5, light-columns 4.
- Capture: page HTML fetched once in 02 (name, meta, og image, Family Spec Sheet, Installation Instructions, BIM, siblings);
  06 called the two JSON APIs each page calls: family (api.we-ef.com/api/v2/family/<slug>, US locale) and parts
  (we-ef.com/api/v3/public/luminaires/<slug>/items). Lead lines 0-142 + 214-284 (hand-off), split-5 lines 143-213 (+214-232
  overlap, merged on URL key). Gap 2 s per browser, tabs 2 -> 6. 0 blocks, 0 429, 1 goto timeout in 01 (gap 2.5 s for 20 pages).
- API 404s: family 34 records (RFL110 x4, FLC331/341 x12 (both folders), efc120-two-sided, 5 poles...), items 5 (poles):
  those lines keep spec sheet + install from the page HTML; poles are not luminaires (no parts).
- Outcomes (lighting-results.csv, 285 lines, one per URL key): found 285, page_only 0, unavailable 0, not_found 0. catalog gap rows 0,
  so new 285, gaps filled 0.
- Per field (products with value / 285): sku 285, name 285, description 285 (family API text, else meta), image 285,
  spec sheet 285 (Family Spec Sheet PDF), install 263, catalog 128 (active print-media PDFs), IES 272 (per-part photometrics),
  specs 263 (family spec fields), certificate 0 = not published (UL/ETL/CSA listing text in products.csv evidence).
- Models: 6,486 part IDs (models.csv), each with its own spec PDF and IES URL.
- Document types: family spec sheet (generated PDF), part spec sheet, install instruction, manual (few), catalog / colour chart /
  technical info (print media), BIM/Revit zip, CAD dwg, IES photometrics. No certificate documents.
- Dupcheck: `dupcheck.py we-ef.com` -> 285 URL keys, repeated 0, shared 0, GATE PASS. Variant pages same sku: 0.
- Top gaps: (1) install guide missing on 22 pages (not published for those families); (2) no certificate documents;
  (3) sitemap has no product URLs (discovery depends on sibling links, see skill-gaps.md #1).
