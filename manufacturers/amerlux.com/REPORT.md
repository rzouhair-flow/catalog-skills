# amerlux.com REPORT

## lighting run (fixed proxy)
- Stages: 01-05 pass (bot tier open), 06 pass. Time 15:20-15:42 UTC 2026-12-13 (about 22 min); 1 browser, 2-6 tabs, 2 s gap; 0 blocks.
- Platform: WordPress shell + Lighting Exchange lex-cms (Next.js); every product page's __NEXT_DATA__ holds the full product incl. downloads.
- Discovery: /lex-cms/products/all = 323 products (7 listing pages); product-sitemap = 200 legacy WP URLs (104 match a lex slug,
  95 unmatched fetched: 83 redirect to lex products (10 not in the listing), 12 serve a generic page = not_found).
- Products by top collection: see products.csv `category` (lex collections). Models: 562 unique model codes from "Model:" lines (models.csv).
- Document types: Primary Spec Sheet / Specsheets (spec), Install Guides, Photometry (IES), BIM & CAD (rfa/dwg, not in result columns), Sell Sheets (2).
  All hosted on www.lighting.exchange/downloads/m-61/. Certificates: not published (Listings attribute: CSA/UL/ETL text only).
- Outcomes (345 URL keys): found 327, page_only 6, not_found 12. Per field: spec 324, install 226, IES 248, image 333, description 333, sku 333.
- REF: none (no by-host file); catalog 287 gap rows (miss_install 279) -> gaps filled n/a; install guide now on 226/333 products.
- Top gaps: 1) no REF to map catalog rows to lex ids; 2) install guide absent on 107 products (poles/brackets/accessories mostly);
  3) no certificate documents.
