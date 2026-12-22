# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 01/02 | Cloudflare WAF block page ("Sorry, you have been blocked") for engine, curl (any UA) and fresh browser context | stopped after 2 block pages (rules 3.4); no proxy (rung 3 needs user) | rung 3 decision for the user (proxy) or vendor list/sheets from another source |
| G2 | 03_survey | `site_survey survey` (`classify_pages`) | 30 product pages measured | sample_size 0, all 30 `other` (WooCommerce/Elementor pages: no JSON-LD Product, no sku, spec table, docs as `a[href*=spec-sheet]`) | https://electricmirror.com/luna-lighted-mirror-hospitality/ | fixed here: hand CSS routes, `site_survey check --cache-only` 30/30 sample + 20/20 unseen (raw recipe kept as survey-raw-recipe.json.bak). Pack: treat h1 + per-page spec-sheet PDF link as product |
| G6 | 02-06 | engine fetches | pages over plain HTTP | Cloudflare blocks rung 1-2; rung 3 (user proxy) in Playwright MCP context, 193 pages + sitemaps captured, imported with import_browser_pages.py, no `--html-dir` | https://electricmirror.com/product-sitemap.xml | stopgap capture per _tools/browser-capture.md; use only an approved private proxy configuration |
