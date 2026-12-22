# Report: landscapeforms.com

| Stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass (260 product URLs from products sitemap; /lighting listing 35, all in sitemap) |
| 03_survey | pass (no engine survey; recipe = capture.js) |
| 04_playbook | pass (capture.js field map) |
| 05_check_12 | pass (12/12 spec, install, IES, brochure; 0 blocks) |
| 06_run | pass (260/260 pages 200, 0 blocks, dupcheck GATE PASS) |
| 07-09 | not run |

## lighting run (fixed proxy lead; p4 split-4, p2 split-2), 2026-12-13
- Brand: "Landscape Forms Lighting" (TBD row 92) = Lighting section of landscapeforms.com; full site captured (260 products).
- Bot tier open (Cloudflare, no challenge). 1 same-origin fetch() per page, gap 2 s, tabs 2 -> 6. Time: 07:49-08:03 UTC (about 15 min).
- Products by category (page category link): lighting 54 (pole-mounted 22, bollards-path 8, wall-mount 8, catenary 7,
  accent 5, column 4); furniture 202 (benches 67, chairs 29, tables 29, litters 19, sun-shades 16, planters 13, bike-racks 10,
  accessories 7, bollards 6, shelters 3, sofas 3); structure 4. Note: the /lighting listing shows outline-bollard, northport-bollard
  (page cat furniture/bollards) and charging stations / power pedestal (furniture/accessories); they carry IES files.
- Outcomes (lighting-results.csv, 260 lines): found 260, page_only 0, unavailable 0, not_found 0. REF rows: none (no by-host JSON); new 260, gaps filled 0.
- Fields, all 260 / lighting 54: name 260/54, description 260/54, image 260/54, spec sheet 260/54, install 219/54,
  catalog/brochure 238/54, IES 58/54, certificate 0/0 (`not published`), sku 0 (`not published`).
- Document types (doc links): Brochure 470, Finishes and Materials 436, Product Data Sheet 426, Sustainability 422,
  Installation Guide(s) 221, Specification Sheet 96, IES Files 58, Planning Guide 32, Care and Maintenance 22, Carbon Footprint
  Verification 16, Applications Guide 13, Assembly Guide 7, HPD 6, EPD 3, FAQ 12 (others in products.csv evidence).
- Sitemap vs listing: sitemap 260 product pages (+1775 document/image entries); /lighting listing 35, all in sitemap; 19 more
  lighting pages only reachable via sitemap/sub-listings.
- Duplicates: 260 URL keys, repeated 0, shared with other hosts 0 (dupcheck GATE PASS); variant pages 0.
- Blocks: 0.
- Top gaps: 1) no SKU/model numbers on pages (only CAD/SKP finder xls); 2) no certificates published (EPD/HPD only);
  3) 41 furniture pages have no install guide.
- Feed: ask Landscape Forms for a model + document export.
- Next step: 07_links / 09_etim on lighting rows if wanted.
