# lambertetfils.com report

## lighting run (fixed proxy)
- Stage checks: 01-05 pass (Shopify, bot tier open), 06 pass. Time: about 20 min. Blocks: 0.
- Discovery: sitemap_products_1.xml 189 = /products.json 189 (diff 0); 39 collections are filters over the same set.
- Captured: 143 product pages by same-origin fetch (46 material/cord samples + tote not loaded: no documents).
- Products by type: Pendant 86, untyped fixtures/objects/bulbs 33, Ceiling 6, Table 6, Wall 5, Floor 4, samples 49.
- Outcomes (189 url keys): found 131, page_only 57, unavailable 1 (matiere-premiere 404 in en-us).
- Fields: description 188, image 188, spec sheet 131, install guide 126, IES 108, catalog 0, cert 0. Models 186 (variant SKUs).
- Document types (Downloads metafield, Google Drive links): Product Sheet / Sale Sheet, Installation Manual (UL/CE, hardwire/softwire,
  remote driver, recessed canopy), IES files, 3D files, colour temperature (CCT) adjustment guide.
- catalog gap: 20 rows (miss_spec 20, miss_install 20); no by-host REF, so gaps filled = n/a.
- Top gaps: (1) docs are Drive view pages, not direct PDFs; (2) no certificates published; (3) no catalog link on product pages.
