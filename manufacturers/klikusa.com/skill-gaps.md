# Skill gaps: klikusa.com

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | product URLs | exit=2, home/sitemap 403 (curl -A Mozilla/5.0 also 403) | https://www.klikusa.com/ | fixed here: rung 2 browser read wp-sitemap-posts-klikusa_products-1.xml (33) |
| G6 | 02-06 | site_survey / site_playbook | read browser pages | no --html-dir: captured via browser, imported with _tools/import_browser_pages.py (stopgap) | - | add --html-dir |
| G2 | 03 | site_survey survey | name/sku/image routes | name = bare h1 (category prefix glued: "Handrail lightingLEDpod 50"); sku, image not found | /products/model/ledpod-50/ | hand CSS h1.entry-title span, div.half img@src; survey should prefer a child span when h1 has mixed text |
| G3 | 04 | check-12 rule | 12 unseen | 11: n=33, sample 21 (n-12) + 1 learned page (mistik) outside the sample | - | small sites: pick learned pages from the sample, or sample n-12-learned |
