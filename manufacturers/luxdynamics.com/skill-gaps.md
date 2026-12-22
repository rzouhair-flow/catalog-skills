# Skill gaps: luxdynamics.com

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | blocked or URLs | exit=2, http_status {}, blocked false: engine httpx RemoteProtocolError (connection dropped); curl 200 | https://luxdynamics.com/ | rung 2 browser; report drops as blocked |
| G2 | 02 | product-sitemap.xml | live products | 6 /product/qs-* 404 (stale WooCommerce); real catalog = 10 Elementor series pages in nav | /product/qs-36-840/ | dead-urls.txt |
| G3 | 03/04 | survey / check-12 | 25 sample, 12 unseen | n=10: sample 3, check 7 | - | small-site rule for n < 15 |
| G4 | 03 | site_survey | image/category | og:image = UL badge strip; BreadcrumbList = series name | /ik10-series/ | flag badge images as furniture |
| G6 | 02-06 | browser capture | --html-dir | import_browser_pages stopgap | - | --html-dir |
