# Skill gaps: lightingservicesinc.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 03_survey | site_survey survey | sku and document routes per accordion | sku not_found (h1 is the series heading), spec_sheet/installation/cad routes = generic "a[href] document link" (no section), category not_found | https://www.lightingservicesinc.com/product/lp1-superspot-series | survey: try h1 as series sku when no code label exists; emit section-scoped CSS (accordion body id) for document routes; fixed here by hand CSS (#spec-sheet, #installation-instructions, #cad, #brochures, #technical-info) |
| G2 | 04_playbook | seen.txt rule | 12 unseen check pages | learned + 30 sample + 20 re-check leaves 8 of 58 | https://www.lightingservicesinc.com/products | small hosts: seen = learned + survey sample (re-check ran CSS routes, not the playbook); here check-12 = 8 untouched + 4 re-check pages |
