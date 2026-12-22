# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## sample gap run (fixed proxy, lead), 2026-12-11

| # | stage | issue | fix here | pack fix proposed |
|---|---|---|---|---|
| E1 | 02 | All 30 REF product_url values are Drupal category pages (body.path-taxonomy) that list 0-5 child product nodes; 4 list none (landscape-lightpost/receptacle-post/splicepost-0, temporary-led-lighting-accessories). | REF pages -> family-urls.txt; their stated child links (65, all in sitemap.xml) -> product-urls.txt; gap-ref-urls.txt = 30 REF + 65 children. Rows filled from their children's pages, evidence names the children. | catalog should re-point category rows to the product nodes (same as hubbell G15). |
| E2 | 03 | Survey left sku and image not_found and read category from `nav[class*=breadcrumb]` (0/n in replay). | Hand routes: `.field--name-field-part-numbers-cat-number .field__item`, `main a.colorbox[href]`, `ol.breadcrumb li.breadcrumb-item`, description `.field--name-body`. | Survey: try Drupal field classes for sku and colorbox gallery links for image. |
| E3 | 04 | Certification badges link to site pages `/product-certifications/<mark>`, not documents. | Separate field `certifications` (marks); `certificate` = compliance document buttons only (UL Compliance File). | Name the mark-vs-document split in playbook.md. |
| E4 | 03-06 | Rung 3 only (brief): engine survey/replay run with --cache-only / --html-only on browser captures (G6 stopgap). | capture.js + drain.sh in 06_run/output/gap-capture/. | `--html-dir` (G6). |
