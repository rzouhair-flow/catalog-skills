pass 713 urls: 662 = every unique /products/* loc of /sitemap.xml + 51 found on family-page listings (JSON-LD ItemList) but missing from the sitemap (all 51 redirect with ?cat= to product pages already in the sitemap: 0 new products, merged on the URL key).
Sources: robots -> /sitemap.xml (one urlset: 2421 unique locs = 662 /products/, 1555 PDFs under /Customer-Content/www/products/Files (752 SPEC_SHEET), 126 portfolio, 34 case-studies, 14 markets, misc pages); /llms.txt family list; /technical-downloads/ (central library, ?Group=9 spec sheets, 12 install, 13 photometrics).
Pages are product (JSON-LD Product) or family/category (JSON-LD CollectionPage with ItemList children): kind is set at capture, products.csv keeps only products; category children are compared with the sitemap at merge (sitemap vs listing check).
Site search /search/ is robots-disallowed: not used. No product finder.
Over 60 pages: split over 5 browsers (proxies 1-5).
