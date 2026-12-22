# Skill gaps: basor.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | `scrape.py --discover-only` | product URL list | not run: gap brief allows plain HTTP only for robots/sitemaps; robots.txt, /sitemap.xml, /ecatalogo/sitemap.xml all 404 | https://www.basor.com/robots.txt | REF stated URLs used as the 02 list (gap brief); discovery from the eCatalogue left menu would need a browser-only discover mode |
| G2 | 03 | `site_survey survey --cache-only` | product pages recognised | 30/30 classed `other`, sample_size 0: no JSON-LD/itemprop/og tags; data is plain server HTML | https://www.basor.com/ecatalogo/en/view/results/mml | hand CSS routes in the recipe, proven with `site_survey check` (159/159 sku/name/image); survey could treat an H1 + linked numeric reference table as a product/family page |
| G3 | 03/04 | survey doc-link detection | document links found | Downloads links are `href="javascript:void(0)"` with the PDF URL in `onclick="window.open('<url>')"`: survey sees no documents | https://www.basor.com/ecatalogo/en/view/products/basorfil_-_wire_mesh_cable_trays/accesories_basorfil/foot_ground_pbf | playbook `read` attr `onclick` + `extract` window.open regex (works in --html-only); survey could parse window.open/onclick URLs |
| G4 | 03-06 | browser capture (G6 stopgap) | engine fetch | 159 pages captured in playwright_proxy, 16 batches of 10, GAP 5 s, imported with `_tools/import_browser_pages.py` | - | `--html-dir` for the engine (G6) |
| G5 | 06 | gap-results.csv | links per REF row | no engine command writes the gap-results.csv row file; assembled from c###.json results joined to REF by product_url | - | add a `gap-results` writer next to run_chunks |
| G6 | 06 | gap2-results.csv | links per REF row | same as G5 for gap2: gap2-capture/build_results.py joins REF to gap2-c*.json replay | - | same `gap-results` writer, with a `gap` column |
