# Skill gaps: glpllc.co

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 03 (sample gap) | site_survey survey | CSS routes for title, gallery, description, doc links | proposed only JSON `sku` / Product.image / og routes; no description or doc routes on a Squarespace 7.1 product page | https://www.glpllc.co/products/p/2ba4-24-banner-arm | hand-wrote `.product-detail h1.product-title`, gallery `data-src`, `.product-description`, `main a` doc routes; add a Squarespace 7.1 product template |
| G2 | 05 (sample gap) | 05_check_12 contract | 12 unseen pages | host has only 4 REF URLs (1 learned, 3 unseen) | - | checked 3/3; noted "12 impossible" |
| G3 | 06 (sample gap) | no engine writer | `gap-results.csv` per REF row | no command joins replay JSON to REF rows | - | joined by URL in a one-off read-only inline script |
