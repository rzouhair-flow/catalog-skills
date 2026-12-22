pass 2226 urls
Rung 1 blocked (probe: 403 robots, 403 home; scrape.py --discover-only exit=2, 0 urls) -> redone on rung 2 (Playwright MCP, own context): https://www.acuitybrands.com/sitemap.xml (200, 4,084 locs) -> 3,393 /products/detail/ URLs in product-urls.txt; 118 /products/family/ URLs kept apart in family-urls.txt (family landing pages, client-redirect to brand subdomains, e.g. podz-canless-downlights -> juno.acuitybrands.com). No Crawl-delay.
Samples opened (both product pages, 200, stay on www): .../718980/lithonia-lighting/1290l-shoplight/1290l-shoplight (h1 "1290L SHOPLIGHT"), .../2825497/holophane/mcrm-running-man-combo/thermoplastic-running-man-combo (h1 "MCRM Running Man Combo").
summary.json/discovered.json are the rung-1 (blocked) output; product-urls.txt is from rung 2 (gap G3).

Scope filter applied for stage 06. See probe.txt for the exclusion counts.
