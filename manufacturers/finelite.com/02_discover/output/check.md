pass 114 urls (rung 2: Playwright MCP browser; home menu + /products + /products/collection, 116 /products/ links minus finelite-finishes and collection)
rung 1: probe robots 200 / home 200 (curl, 'Mozilla/5.0'), but scrape.py --discover-only exit=2, source link_crawl, 0 candidates (engine httpx; known-sites: product pages 403 to engine fetcher). First Check branch never fires on probe codes: gap G1.
sample opened: /products/hp2/standard/direct (200, "HP-2 Direct", tech sheet + IES links), /products/series-12 (200, "Series 12 Collection", 4 tech sheets): both product pages.
No sitemap in robots.txt; robots has no Crawl-delay.
