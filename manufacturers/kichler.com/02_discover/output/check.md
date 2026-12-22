pass 5734 urls (lighting-ref-urls.txt). Source: sitemap.xml (single urlset, 6,013 unique locs) minus content sections (customer-care, lighting-ideas,
tips-guides, legal, professionals, utility pages, top shelves). 5,380 end in a SKU token; 354 other /products/ pages (collection and shelf pages,
plus hyphenated SKUs like C2607-BK, 300054-CPZ) are kept: capture types each page from its JSON (productDetailPage vs shelfPage).
Listing: shelf/collection pages render products client-side from Algolia (page JSON holds filters only), so the listing is compared through each
product's sibling finish URLs (product.urls) collected in capture: new sibling URLs not in the sitemap are reported at merge.
Site search: /search uses Algolia, query strings Disallowed (/*?) -> not used. Product finder: none.
Order: check-12 (one per category) first, then sitemap order (alphabetical within section).
