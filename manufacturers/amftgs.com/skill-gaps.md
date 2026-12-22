# Skill gaps: amftgs.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | In-scope individual product URLs | Sitemap and Cord Grip Connectors listing expose a single NMCG series page | https://amftgs.com/cord-connectors-non-metallic/ | Separated the family from the product queue and recorded the exact REF match. Add a family-only track for series-level REF. |
| G2 | 02 | manufacturer data-sheet index | A spec sheet reachable from the product detail route | NMCG sheet is indexed separately | https://amftgs.com/product-data-sheets/ | Matched the family sheet via publisher index. Add a documented index fallback. |
| G3 | 02 | scrape.py --include | Apply the observed NMCG path filter | A regex anchored at the start of the path matched zero because the filter sees the full URL | https://amftgs.com/cord-connectors-non-metallic/ | Matched the URL suffix and recovered exactly one family URL. Document the URL input to the include regex. |
| G4 | 02 | Family-page rule | Capture orderable SKUs from the family HTML table or list | The NMCG detail links a dimensional graphic and publishes no orderable SKU rows in HTML | https://amftgs.com/cord-connectors-non-metallic/ | Rechecked the listing, detail and sheet index. Preserved the image and family sheet URLs and held the orderable-SKU check pending document review. |
| G5 | 03 | `site_survey survey --cache-only` | product page recognised | gap scope page https://amftgs.com/cat-table/ is one HTML table of 1,286 catalog rows; survey: page_kinds other 1, no_product_pages_in_sample | https://amftgs.com/cat-table/ | hand CSS routes per table column in the playbook (variant cat_table); survey could recognise a catalog table (code column + link columns) as a family page |
| G6 | 04/05 | check-12 | 12 unseen pages | gap scope = 1 page, learned in 04; no unseen page exists | - | 05 replayed the same page; contract could allow this for scope < 2 |
| G7 | 06 | gap-results.csv | per-row spec sheet that matches the row | row AH 50B's Data Sheet link is AMFICO-AC-MC-Saddle-Connectors (wrong family); siblings link the AHB Ground Hubs sheet. Playbook reads table columns flat, row join done outside the engine; no gap-results writer | https://amftgs.com/cat-table/ | sheet left empty, sibling sheet named in evidence; engine could read per-child link columns and flag file names that do not match the row family |
| G8 | 02-06 | browser capture (G6 stopgap) | engine fetch | 1 page captured in playwright_proxy, GAP 5 s, imported with `_tools/import_browser_pages.py`. 02 product-urls.txt replaced by the gap REF URL (earlier list kept as product-urls.pre-gap.txt, check as check.pre-gap.md) | - | `--html-dir` for the engine |
