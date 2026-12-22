# Skill gaps: lightart.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 03 | site_survey survey | sku route found | 0/30; code only in `<product-action-block entry-sku>` attribute | https://lightart.com/product/radielle-candlestick | fixed here: css `product-action-block@entry-sku` (series, 20/20 unseen). Pack: survey should scan custom-element `*-sku` attributes |
| 2 | 03 | site_survey survey | category = family | JSON-LD breadcrumb "Homepage > name" flagged furniture, no other route | https://lightart.com/product/ribbon-drum | fixed here: css `h2.gallery-subtitle`. Pack: try h1's sibling subtitle when breadcrumb is furniture |
| 3 | 03 | site_survey survey | specs empty or real | partial route `div.wysiwyg.content-grid-text` = empty image-caption divs counted as "56 rows" | https://lightart.com/product/somari-stack | fixed here: specs not published. Pack: drop specs routes whose rows are all empty |
| 4 | 03 | site_survey survey | children = family parts | "Related Products" cards counted as children (6/30) | https://lightart.com/product/clear-coil-m6 | fixed here: children not published. Pack: exclude sections headed "Related Products" |
| 5 | 03 | site_survey survey | page_type static | `js_app_shell` though all fields are in plain HTML | https://lightart.com/product/radielle-candlestick | noted in recipe; no render needed |
