# Skill gaps: harger.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | `scrape.py --discover-only` | product URL list | not run: gap brief scope = REF stated URLs; plain HTTP only for robots/sitemaps. sitemap.xml lists all 44 REF URLs (493 /product/ URLs) | https://www.harger.com/sitemap.xml | none needed for gap runs; full runs can use the sitemap with `--include '/product/'` |
| G2 | 03 | `site_survey survey --cache-only` | product pages recognised | sample 0, every field `no_product_pages_in_sample`: Drupal Commerce pages with no JSON-LD/itemprop/og product tags | https://www.harger.com/product/bent | hand CSS routes in the recipe, proven with `site_survey check` on all 44 pages; survey could treat an H1 + variations table with a code column as a family page |
| G3 | 04 | `site_playbook check --html-only` | a field with 2 optional read steps keeps the first value found | the last step's result replaces earlier ones (step 1 ok + step 2 FAIL = empty field) | https://www.harger.com/product/3rd-rail-lug | specs uses one comma selector; install guide image split into an extra field `installation_image`; engine could merge or stop at the first successful step |
| G4 | 06 | gap-results.csv | per-SKU spec sheet | documents sit per variation row (Documents icons: Technical Data Sheet / Customer Drawing); the playbook reads them flat per page, so a sheet cannot be tied to its code; no engine writer for gap-results.csv | https://www.harger.com/product/butt-splices | row file assembled from c###.json + cached page rows (SKU cell -> own row's icon links); engine could read per-child documents (`children` with link columns) |
| G5 | 03-06 | browser capture (G6 stopgap) | engine fetch | 44 pages captured in playwright_proxy, 5 batches, GAP 5 s, imported with `_tools/import_browser_pages.py` | - | `--html-dir` for the engine (G6) |
| G6 | 02 | url_note rows | product page via site search | `/search/` is robots Disallow; XGP2.5/2.55CM and GRD58I matched by exact SKU across captured family tables (sitemap candidates ground-plates*, ground-rod-drivers) | https://www.harger.com/robots.txt | REF export could keep the family URL for these rows |
