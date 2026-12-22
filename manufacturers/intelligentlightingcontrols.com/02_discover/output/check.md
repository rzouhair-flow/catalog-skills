pass
171 product URLs in lighting-ref-urls.txt (= product-urls.txt). Sources: 41 listing pages (5 browse-all, 1 software page, 35 product-category;
all 200 via fetch in the proxy-4 browser; 411 teaser nodes -> 167 unique products after dropping the /index%2Ephp/ prefix on 20 of them)
+ 4 sitemap-only root pages (ID0023, lightleeder-retrofit-lighting-control-panels, occupancy-sensor-power-pack,
partner-products-relays-powerpacks; capture flags them SOFT404 if not a product node).
Sitemap (robots -> /sitemap.xml, plain HTTP 200): 1,018 URLs = 790 /resources/ document pages, 34 product-category, 7 /products/,
3 company, 184 root pages (171 products after removing 13 company/demo/error/contact pages). Listing vs sitemap: every listing
product is in the sitemap (after the index.php prefix fix); 4 sitemap root pages are on no listing (kept, above).
Empty categories: specialty-relays-ul924-emergency-bypass-relays, evo-integrated-controls, greengate-dimmers, greengate-switches,
digital-occupancy-sensors (0 nodes). Site search disallowed (/search/) -> not used; no product finder.
Documents are attached on each product page (resource views), so /resources/** pages are not browsed. No REF by-host file.
