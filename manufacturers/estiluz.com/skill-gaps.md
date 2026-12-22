# Skill gaps: estiluz.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | en_US product URLs | filter all_pages: 625 candidates mixing es/en/en_US sitemaps | https://www.estiluz.com/robots.txt (4 locale sitemaps) | fixed here: `--include '/en_US/(suspension-lights|wall-lights|floor-lamps|table-lamps|ceiling-lights|outdoor)/'`. Pack: `--locale` option / prefer the sitemap matching 01's locale |
| G2 | 02 | scrape.py --discover-only (sitemap source) | every live product | en_US sitemap stale: misses 21 listed products (compass, belt, loop, thales, tik-4090/4091, outdoor tik); lists 17 now-404 + 12 redirecting URLs | https://www.estiluz.com/en_US/wall-lights | fixed here: added category-listing links, curl -L status probe; 404 -> dead-urls.txt, redirects -> redirect-only-urls.txt. Pack: discovery should union sitemap with listing links + drop non-200 |
| G3 | 03 | site_survey survey | sku/image routes | sku + image not_found (no JSON-LD, no og:image); specs partial 15/30 via generic div.item | https://www.estiluz.com/en_US/wall-lights/frame-4050-4053 | fixed here: hand CSS routes `.tech_div p.product-section-title` (code = last token), `.slide_prod_sm img@src`, `.tech_div .product-spec-information`, `a[download-type="spec_sheet"]@href`; proved 20/20 (sheet 18/20) with site_survey check. Pack: survey could try `download-type`/data attributes and per-block section titles |
| G4 | 03/05 | site_survey survey | spec_sheet status reflects pages that publish none | survey said proven 28/30; 05 got 10/12 because 2 pages print no sheet (not a route miss) | https://www.estiluz.com/en_US/floor-lamps/circ-3729 | fixed here: recipe spec_sheet -> partial + not_available_when. Pack: 05 should score a field over pages that print it, or survey threshold should leave headroom |
