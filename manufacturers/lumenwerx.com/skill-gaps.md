# Skill gaps: lumenwerx.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | `scrape.py --discover-only` | one URL per product | 419 = 208 English + 209 `/fr/` copies + 2 listings; 02 Check (2 samples) missed it, 03 sample was half French | https://lumenwerx.com/fr/product/aera-3-downlight/ | fixed here: `scope paths: /fr/` in scope.md, dropped 209. Pack: discovery drops `hreflang` alternates / language prefixes (`/fr/`, `/de/`) by default; 02 Check counts path prefixes |
| G2 | 03 | `site_survey survey` | specs from the product's spec block | top route `div.featured-grid-item-hover.color-4` = 'You might be interested' related-product tiles (24/30, same 16 rows) | https://lumenwerx.com/product/compass-button/ | fixed here: hand route `#specifications .lwx-cats (label, value)`, old marked site_furniture. Pack: flag a spec route whose row count is identical on >=80% of pages as furniture |
| G3 | 03 | `site_survey survey` | category | only JSON-LD BreadcrumbList (furniture, = product name) | https://lumenwerx.com/product/ubik/ | fixed here: hand route Product Type spec row. Pack: survey tries a 'Product Type' / 'Category' spec label as category route |
| G4 | 04 (lighting) | `site_playbook check` | description on every product | curvia-acoustix-blank: paragraph is a pasted `div.RichText3-paragraph`, not `<p>`: description empty (1/208) | https://lumenwerx.com/product/curvia-acoustix-blank/ | fixed here: description css adds `.content-text > div[class*="RichText"]`, 12/12 (05_check_12/output/lighting). Pack: description fallback to the first text block after the h1/subtitle when no `<p>` |
