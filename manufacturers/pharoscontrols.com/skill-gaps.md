# pharoscontrols.com skill gaps (lighting, 2026-12-13)
- Install guides are absent on product pages and live only on doc listing pages (/support/directory/): mapped by file name in build_results.py (rule 3.10). Proposal: capture.js template should record the nearest heading per doc link (done here) so listing docs can be matched without page-by-page hunts.
- Generic "Pharos Installation Guide" covers several current Designer products (LPC, BPS, RIO A, EDN, SDI) with no own sheet; legacy guides rev 3/8 name the products they cover in the link text. Marked in products.csv evidence.
- Companion-plugin /sitemap.xml is stale (2017 /products/* URLs that redirect); robots-listed Yoast index is the real one.
