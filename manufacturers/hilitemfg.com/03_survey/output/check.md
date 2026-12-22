pass flagged: sku series code
etim: not published; listing: name, prd_number, image from /service/api/<category_path> (documents, descriptions, and spec tables require product-level /service/api/<product_path> or rendered product pages); blind check and unseen check left to 05's 12 held-out pages
- sample_size: 40/40 product pages (captured via browser browser waiting for h2.product-inner-head, imported to cache, zero fetch_failures)
- verified 3 sampled pages (classic-layered-vapor-jar-stem-mount -> H-FGU, H-7625 -> H-7625, b-23-gooseneck-arm -> B-23): sku values differ per page and match printed series/model codes in #baseoption_table
- verified proven fields (name, category, image, specs, sku) against 2+ sampled pages: all genuine product data; removed site_survey false positive div.box-shadow-seller (Related Products) and excluded site-furniture LED SPECS / Color Chart PDFs
- public JSON API verified on 6 product URLs (3-segment and 4-segment) + 2 listing URLs: GET https://hilitemfg.com/service/api/<path> returns HTTP 200 JSON with all product fields
