# Skill gaps: hilitemfg.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 03_survey | `site_survey survey --cache-only` | Detect rendered React SPA product fields (h2.product-inner-head, #baseoption_table, .product-gallery-image-frame img, .breadcum-main) and ignore Related Products | Reported 0/38 for sku/name/category/image, flagged `.related-products-section .box-shadow-seller` as `specs` (31/38) and related links as `children` | https://hilitemfg.com/vapor-jars/classic-layered-vapor-jar-collection/classic-layered-vapor-jar-stem-mount | Exclude `.related-products-section` / carousel clones from spec and child detection; hand-edited recipe JSON for hilitemfg.com. |
| G2 | 03_survey / 05_check_12 | `_tools/import_browser_pages.py` + `site_playbook check --html-only` | Replay React SPA via `--html-dir` or direct JSON API route (`https://hilitemfg.com/service/api/<path>`) | No `--html-dir` switch (G6) and `site_playbook --html-only` cannot fetch a paired JSON API endpoint directly; used Playwright MCP `browser` (wait for `h2.product-inner-head`) + cache import for 03/05, and documented the plain-HTTP `/service/api/<path>` route for deterministic bulk workers. | https://hilitemfg.com/rlm-shades/castguard-bell-shade/castguard-bell-post-light | Add `--html-dir` and JSON-API fetch step to `site_playbook`; keep Playwright wait-for-selector when capturing Vite SPAs (fixed 1.5 s sleep missed 3/40 pages). |
