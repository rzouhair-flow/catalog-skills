# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- G1: Woo `SKU:` field is an internal hash (e.g. 569fb1dd93b6); fix here: sku = h1 model code. Pack: flag hex-hash SKUs in site_survey.
- G2: product pages carry related-product download blocks (`.product-details .download-buttons`); fix here: read only the
  `.summary.entry-summary` block. Pack: scope document selectors to the main product summary.
- G3: install guides not published anywhere on epl.com (0/17 check pages, no resource page); recorded as not published.
