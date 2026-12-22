# Skill gaps: evenlite.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | product URLs from the sitemap chain | read only the WP sitemap (23 locs), kept `<![CDATA[...]]>` wrappers in URLs, did not follow the nested `lex-cms/sitemap.xml.gz` it lists; `--url <gz>` collapses to origin; filter all_pages, 0 products | https://www.evenlite.com/sitemap.xml | strip CDATA in loc parsing; follow nested sitemap URLs (incl. .gz) listed as `<url><loc>`. Fixed here: product-urls.txt = `/lex-cms/product/` locs of the site's lex-cms sitemap (123 = listing total_count 123) |
| G2 | 03 | site_survey survey | Lighting Exchange (lex-cms) product pages recognised as product | page_kinds other 30, every field no_product_pages_in_sample (name is h2.lexcms-product-name, no h1 name/JSON-LD/og:image) | https://www.evenlite.com/lex-cms/product/42442-razor-mk3 | add a lex-cms page signature (`.lexcms-product-name`, `__NEXT_DATA__ props.pageProps.product`) to observe(). Fixed here: hand CSS routes, proven by site_survey check (30 cache + 20 unseen) |
| G3 | 04 | site_playbook (catalog) | product brochures captured as catalog | 03 marked catalog not published; Resources > "Sell Sheets" holds real sell sheets (COLOR-SELECT, RAY-MANTA) mixed with white papers / Tritium notices | https://www.evenlite.com/lex-cms/product/422208-telesis-texcs | Fixed here (lighting 2026-12-13): playbook catalog field `#download-cateogry-sell-sheets a[href*="sell-sheet"]`, 5/12 check, 0 false hits |
