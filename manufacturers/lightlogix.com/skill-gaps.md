# Skill gaps: lightlogix.com

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | blocked or URLs | exit=2, http_status {}, blocked false: engine httpx gets RemoteProtocolError (server drops the connection) on every request; curl 200 | https://www.lightlogix.com/ | fixed here: rung 2 browser; engine should report connection drops as blocked |
| G6 | 02-06 | site_survey / site_playbook | browser pages | imported via _tools/import_browser_pages.py | - | --html-dir |
| G2 | 03 | site_survey survey | product pages recognised | 7/8 called "other" (no JSON-LD Product); BreadcrumbList category = product name | /products/d-series-flood/ | hand CSS; survey should reject a breadcrumb category equal to the name |
| G3 | 04 | check-12 | 12 unseen | 11 (n=20 < 25) | - | small-site rule |
| G4 | 05 | site_playbook check | spec sheet only | .product-buttons also held 'IES Files' zip | /products/high-ambient-explosion-proof-round/ | fixed: text filter; photometry field |
