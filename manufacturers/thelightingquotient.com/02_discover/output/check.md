pass
- robots.txt: Allow /; Disallow /api/ /_next/ /admin/. sitemap.xml: 60 locs, only 3 product-detail (S100 S112 S150) + listing/filter/gallery/news pages.
- Listing /product?brand=["elliptipar"] is JS-built from POST meili.thelightingquotient.com/indexes/product/search (filter brand IN [elliptipar], limit 500): 74 hits (estimatedTotalHits 74), saved meili-elliptipar.json.
- Sitemap vs listing: 3/74 product pages in the sitemap; 71 listing-only.
- Product finder/configurator: /product-configurator/<configuratorID> (73/74 have one); configurator models not enumerated (configurator is an order-code builder, no model list).
- lighting-ref-urls.txt = 74 lines (/product-detail/<title>), 0 duplicates.
