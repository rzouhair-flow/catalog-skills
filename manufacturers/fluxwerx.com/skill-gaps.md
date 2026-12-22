# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 02 | scrape.py --discover-only | product URLs with slugs | sitemap gives /products/<id> only (+30,31 that 302 to 22,25) | https://www.fluxwerx.com/sitemap.xml | used home menu's 31 /products/<id>/<slug> links; dupes dropped after browser status check | discovery: follow redirects of sitemap ids and dedupe by final URL |
| 02-06 | Crawl-delay 300 | rung 1 | engine caps at 15 s; D4 -> rung 2 | /robots.txt | browser capture 31 pages, 1 tab, 5 s, 0 blocks (G6 stopgap import) | engine --html-dir / browser import as a first-class step |
| 03 | site_survey survey | sku/category/drawing_cad routes | sku/category not_found; BIM/CAD JSON group missed | 6/inbox | hand-marked not published; drawing_cad JSON route by hand | survey: read every .js-files-support JSON category |
| 04 | check-12 rule | 12 unseen pages | site has 31 products; 03 sample >= 25 leaves 6 | product-urls.txt | survey re-run at 25 (cache), check on all 6 unseen | allow check-N = min(12, urls - 25) for small sites |
| G5 | 04_playbook (lighting 2026-12-13) | catalog field + variant match | catalog mapped when the page lists one; html-only replay matches the product variant on served HTML | (1) no catalog field: the '<Family> \| Product Catalog' row sat only in other_docs (17/31 pages), so 31 gap rows read `catalog` missing; (2) match css `.js-files-support` reads text, empty in served/fetched HTML (JS fills it), so fetched pages were unmatched. Fixed: catalog = Other Files rows titled catalog/catalogue/brochure (json_select item_label); match = url `/products/\d+/` + h1. 05 lighting check 12 cached pages: catalog 6/6 pages that list one, other fields 12/12, 0 live requests | https://www.fluxwerx.com/products/16/profile | survey: map catalog/brochure rows out of generic "other files" groups; variant match on server-rendered markers |
