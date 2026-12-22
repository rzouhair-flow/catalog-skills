pass 16688 urls (article pages product_popup.html?<article no>, COM portfolio). Source: the family pages' own listing data
(/solr/zl_en_running/select, the request every family page makes in the browser; fq clearance:2, pf WEB,COM), saved as
lighting-site-index.json: 140 families, 1,228 products (name, bullets = description, photo), 16,688 articles (article no., EAN, type).
Sitemap: 82 family slugs (com-en 77 + 5 in other locales: onlite_local, pure_comsign, ergosign, panos_inf_evo_r, tracks); family
pages render products from the same index, so listing >= sitemap. Site search: robots Disallow (/*/search.html) -> not used.
Product finder: myproduct.zumtobel.com configurators (myTECTON, myPANOS) = configured variants, not stated articles; skipped.
Order: check-12 (one per article type) first, then by family/product so documents shared by a product are adjacent.
