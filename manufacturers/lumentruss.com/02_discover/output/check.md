pass
279 product URLs in lighting-ref-urls.txt (= product-urls.txt): 224 from the site's own products feed (/custom-app/get?lg=en&request=products,
the data behind the /products/ listing: 19 categories incl. 54 Discontinued Products; saved lighting-products-feed.json), then 55 sitemap-only URLs.
Sitemap (robots-named sitemap.xml, no index/children): 113 English /products/?<type>/<slug>; 58 also in the feed. The 55 sitemap-only URLs are
older type paths (?wood/pike, ?led-engine/..., ?luminaire/exa) whose products now sit under ?discontinued-products/ or ?LED-engine-<n>mm/; they still
serve their own page (check: ?wood/pike 200, canonical = itself) -> kept as variant pages, deduped by (brand, sku) in the summary.
Feed-only 166 (new types: optics 26, LED tape 8/10/12/14mm, discontinued). Dropped: ?optics/ (empty slug). No REF by-host file.
