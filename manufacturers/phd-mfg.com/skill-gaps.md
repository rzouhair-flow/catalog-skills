# Skill gaps: phd-mfg.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | `scrape.py --discover-only` | product URL list | not run: gap scope = REF stated URLs; product-sitemap.xml (listed in sitemap_index.xml) returns a WordPress error page, so the sitemap gives 0 product URLs. Also: 8 REF URLs were status-probed once with curl (rung 1) before the browser capture | https://www.phd-mfg.com/product-sitemap.xml | full runs: discover from category listings (/product-category/...) in the browser |
| G2 | 03 | `site_survey survey --cache-only` | sample >= 25 | gap scope has 8 pages; survey on all 8. description is not a survey field; og:image missing on welding-lugs (7/8) | https://www.phd-mfg.com/products/pipe-hangers-devices/structural-attachments/welding-lugs/ | hand routes in 04 (img.wp-post-image@data-large_image 8/8; Elementor shortcode + product-content blocks for description); contract could scale the minimum for small gap scopes |
| G3 | 04/05 | check-12 | 12 unseen pages | only 4 unseen remain after 4 learned (8 in scope) | - | 05 run on the 4 unseen; contract could allow "all unseen" when scope < 16 |
| G4 | 06 | gap-results.csv | engine writer | no engine writer; rows assembled from caaa.json (description joined in page order, 'VIEW DATA SHEET' label dropped) | - | engine writer for gap-results.csv |
| G5 | 02-06 | browser capture (G6 stopgap) | engine fetch | 9 pages captured in playwright_proxy, 1 batch, GAP 5 s, imported with `_tools/import_browser_pages.py` | - | `--html-dir` for the engine (G6) |
| G6 | 06 | gap2 browser capture (fixed proxy) | 200 per page at 5 s pace | 2026-12-12 02:34 UTC, fixed proxy, 1 tab, GAP 5 s: line 0 200, then lines 1-2 page.goto timeout 60 s each, no HTTP status (host silent, no 429/403/captcha); stopped = BLOCK | https://www.phd-mfg.com/products/fire-protection-seismic/threaded-accessories/concrete-anchors | cool-down to 03:20 UTC, resume alone at 1 tab, GAP >= 10 s (robots Crawl-Delay 3); capture.js could treat 2 silent timeouts as a block marker |
| G7 | 06 | gap2 resume (fixed proxy, 1 tab, GAP 10 s) | 200 per page after 45-min cool-down | 2026-12-12 03:30 UTC: 6/9 pages 200, line 4 and lines 8-9 timeout 60 s, no status; streak = BLOCK #2. Slower pace did not stop it | https://www.phd-mfg.com/products/strut-products-accessories/wing-fittings/6-hole-corner-connectors/ | host or fixed proxy path drops connections intermittently; coordinator: parked until after 09:00 UTC; resume at line 4, then 8-241 |
