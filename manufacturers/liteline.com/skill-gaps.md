# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## liteline.com
- 02: engine scrape.py gets 403 on sitemap_index (curl/Playwright 200): discovery redone from sitemaps by curl. Proposal: engine should retry sitemap with a browser UA before giving up.
- 02: sitemap-products.xml mixes 75 /filter/ listing urls with 550 product pages; exclude by path.
- 06 risk (extraction issue, confirmed on 16 sampled pages): every page lists generic /supplyimages/WF10009/KLICK-REQUEST-FORM.pdf first; real spec sheet is <SKU>_specs.pdf or <SKU>-S.pdf (-I = install sheet, _FR/-F = French). A first-PDF rule picks the wrong file. 1 of 16 sampled (PRO-0439) has no PDF.
- 05/06: 46/533 sitemap URLs are soft 404 (200 + title 'Product Not Found'); engine counts them as matched with empty fields. Proposal: replay should flag title 'Product Not Found' as dead.
- 06: category route returns whole breadcrumb ('You are here > Liteline Public > Products > ...'); strip the prefix on import.
- 06: sku is the MASTER_ family code only; orderable codes live in the order guide (not captured, gap for a browser-run family pass).
- 2026-12-20 gapfill repair (`www.liteline.com.json`, backup `pre-gapfill-www.liteline.com.json`):
  - `match.url`: changed `liteline\.com/\d+-MASTER_` to `(?i)liteline\.com/\d+-master_` (sample gap URLs use lowercase `master_` + trailing category slug; fixed 0/12 -> 12/12 matched on proof URLs, covers 572/576 gap URLs; remaining 4 are `/pf_master/` listing pages).
  - `description`: added `#extendeddescription` (12/12 on proof URLs, 486/500 on cached live pages; fills missing `desc` gap on 515 sample URLs).
  - `image`: changed from `#theImages img.thumbimg` (9/12, missed single-image pages with empty `#theImages`) to `meta[property='og:image:secure_url'][content*='/supplyimages/']:not([content*='logo']):not([content*='WF00000'])` (`attr: content`, 12/12 on proof URLs, 496/500 on cached live pages, skips `WF00000/liteline_logo_horizontal.gif` fallback).
  - `spec_sheet`: added `a[href$='_spec.pdf']:not([href*='_FR'])`, `a[href$='Specification Sheet.pdf']`, `a[href$='Specification File.pdf']` (9/12 -> 10/12 on proof URLs; remaining 2 pages `master_pro-0433` and `master_slmt6-rt` publish no spec sheet).
  - Verified with `--html-only --delay 2` (rung 1) -> `runs/sample-gaps-2026-12-20/04_scrape/liteline.com/proof/check-repaired.json`.
