# Report: spilighting.com (SPI Lighting)

## lighting run (fixed proxy, 2026-12-13)
- Stages: 01 pass (bot tier open), 02 pass (sitemap 1707 URLs: 232 family pages, 681 catalog-number pages, 682 numeric aliases), 03 pass, 04 pass,
  05 pass (12/12 every field but cert; ETIM not published), 06 pass (232/232).
- Sitemap vs listing: /documents family dropdown = 231 families vs 232 sitemap family pages; catalog-number pages are linked from family pages (not loaded, rule 3.11).
- Document types (documents page sections): At a Glance (catalog), Spec Sheets, Photometry (IES), Install Sheet, Revit, Product Images. Certificates: none published.
- Outcomes (lighting-results.csv, 232): found 231, page_only 1. Fields: install 220, spec 231, IES 222, catalog 80, image 232, description 225, sku 231.
- Models: 677 catalog numbers in models.csv.
- REF: none (no by-host json); catalog 20 gap rows (all miss_install): gaps filled n/a, install now on 220/232 families.
- Pages: 463 fetches (2 per line + 5 retries after 45 s timeouts), 2 s gap (2.5 s on retries), tabs 2-6, 2 browsers (p2 lead, p3 split-3). Blocks 0. Time about 75 min.
- Top gaps: (1) install missing on 12 families (generic template pages without documents link: novglobext, outlines-*, pavo-*-array, sleksco, trussfocus, mmduplex, ...);
  (2) no certificates published; (3) catalog-number pages (681) not loaded: fields come from family + documents pages.
DONE spilighting.com: 232 products (new 232, gaps filled n/a: no by-host REF vs 20 catalog gap rows), 0 blocks
