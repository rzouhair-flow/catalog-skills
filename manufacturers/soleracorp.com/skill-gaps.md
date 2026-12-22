# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02_discover | scrape.py --discover-only (link_crawl) | product URLs from category listings on a flat `/<slug>.html` site with no sitemap | default filter: 0 candidates, exit=2; `--include '\.html$'` treats menu pages as products and stops crawling (19 info pages) | https://soleracorp.com/pendant.html | link_crawl: always crawl non-product pages even when they match --include, or add `--listing '<regex>'` so listing pages are followed but not emitted; fixed here by curl on the 15 menu listings (DELAY 2) |
| G2 | 03_survey | site_survey survey | 30 sampled /<slug>.html pages classed product | page_kinds other:30, every field 0/0 no_product_pages_in_sample (no JSON-LD, no og, no spec table; h1 + .ipr-files only) | https://soleracorp.com/cedro.html | page-kind heuristic: count a page with h1 + per-page document links (/files/...pdf) as product; fixed here by hand-written CSS routes, proven 30/30 on the cached sample and 20/20 unseen with site_survey check |
| G3 | 05_check_12 | site_playbook replay_page (category) | breadcrumb middle items | category crumb equal to the product name (case-insensitive) is dropped: delta-rail.html "Delta Rail" lost | https://soleracorp.com/delta-rail.html | drop only the LAST crumb when it equals the name, not every crumb |
| G4 | 05_check_12 | contract bar (proven >= 11/12) | proven survey field holds on unseen pages | specs 27/30 in survey (proven at exactly 90%) fell to 8/12 unseen; spec_sheet 10/12 because 2 system pages carry brochures only | https://soleracorp.com/gm-bollard.html | survey: mark a field at the 90% edge `partial`; fixed here by a `system` variant + specs partial |
