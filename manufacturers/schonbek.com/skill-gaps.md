# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (TBD lead, fixed proxy)
| issue | fixed here | proposed for the pack |
|---|---|---|
| site_playbook check (rung 1) stored nothing for uncached /product/<slug>/ pages (they 301 to /products/?product=<slug>); every field "no matching HTML value", status null | captured check-12 in the browser (batch c12), imported, replayed on cache: 12/12 | engine: follow same-host 301 to a query URL and cache under both keys; report the fetch status instead of null |
| in-page fetch from a tab on the heavy home page took 55-110 s per page (tab busy), robots.txt-parked tab 2-10 s | drain.sh step 0 parks the host tab on /robots.txt | _tools/browser-capture.md: park the fetch tab on a light same-origin URL (robots.txt) |
| Update 2 URL key (final URL without query) collapses every product to schonbek.com/products | results key on the sitemap URL /product/<slug>/ (unique, 1,240) | dupcheck: when final URLs differ only by query, key on the requested URL |
| product <title> lacks SKU/type on short-title pages ('Abode | Schonbek') | sku from `aside h1 + section`, category from Info tab Product Type | - |
| 09_etim: `Chandelier` group propagated EC002892 from a single 1/1 rule match instead of EC001743 Pendant luminaire (`group` 2/5 wrong) | marked `group` untrusted in `09_etim/output/spot-check.md` and `check.md` | require >=2 rule matches before group propagation or add category-level Chandelier -> EC001743 rule |
