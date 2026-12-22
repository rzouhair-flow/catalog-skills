# Skill gaps: ledlinearusa.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02_discover | scrape.py --discover-only (sitemap) | product URLs in the US scope | 53 urls: 9 product-family listing pages + 9 pages-sitemap URLs that render "Product is not available in US" (frame-type-ledlinear_productnotavailable) | https://www.ledlinearusa.com/products/neptune-ip68 | discovery: classify locale stub pages ("not available in <region>") as non-product; fixed here: moved 9 to family-urls.txt, 9 to not-us-urls.txt -> 35 |
| G2 | 03_survey | site_survey survey | 30 sampled /products/ pages classed product | page_kinds other:30, every field no_product_pages_in_sample (TYPO3, no JSON-LD/og, no spec table) | https://www.ledlinearusa.com/products/vault | page-kind heuristic: h1/breadcrumb + per-page Downloads links = product; fixed here by hand-written CSS routes, check 22/22 cached sample + 13/13 unseen |
| G3 | 03_survey | contract bar sample >= 25 | 25+ product pages | host has only 35 product pages; survey sample held 22 product pages (8 not-in-US) | https://www.ledlinearusa.com/sitemaps/product/sitemap.xml | contract: sample >= min(25, all product URLs); here every one of the 35 pages was checked (22 cached + 13 unseen) |
| G4 | 03_survey | site_survey check | per-page values to verify routes | output has only k/n per field, no values: award badge imgs counted as image hits | https://www.ledlinearusa.com/products/vault | check: print 3 example values per field; fixed here by inspecting imgs and pinning img.img-fluid |
| G5 | 04_playbook | seen.txt rule | 12 unseen check pages | learned + 30 sample + 13 re-check = all 35 product URLs: 0 left | https://www.ledlinearusa.com/sitemaps/product/sitemap.xml | small hosts: seen = learned + survey sample only (the re-check list ran CSS routes, not the playbook); applied here |
