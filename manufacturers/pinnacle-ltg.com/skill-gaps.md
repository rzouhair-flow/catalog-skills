# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting TBD lead (fixed proxy, 2026-12-13)
| issue | fix here | pack fix proposed |
|---|---|---|
| site_survey classed 30/30 /product/ pages `other` (no SKU printed; codes only in spec PDF names and "(CODE)" text), sample 0 | fields routed by browser walk-through in capture.js; 03-05 checks from capture values | survey: accept og:type=product as a product-page signal |
| no sitemap (robots names none, /sitemap.xml 404); engine link crawl found 103 of 132 | walked /products?page=0..8 in the browser | discovery: follow Drupal `?page=N` pagers on listing pages |
| family paragraph code "(AD14)" shared by ADEO 1x4/2x2/2x4 | SKU = spec PDF stem `<CODE>_LED_SPEC` first | - |
