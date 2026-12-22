# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| # | stage | issue | fix here | fix proposed for the pack |
|---|---|---|---|---|
| G-visa-1 | 03 | `site_survey` classify_pages: JSON-LD Product without sku/mpn and doc names not carrying the URL slug -> 22/30 real product pages marked `other`, sample_size 8 | kept the 8-page recipe, proved every field by hand on cached pages, 05 replays 12 unseen | treat a page with JSON-LD @type Product (even without an id) as a product page |
| G-visa-2 | 03 | survey has no route for `.spec-block` label/value lists or breadcrumbs as category | routed by hand in the playbook | add ul>li strong label/value and breadcrumb category routes |
| G6 | 03-06 | no `--html-dir`: browser pages imported with `_tools/import_browser_pages.py` | used the import tool | G6 |
