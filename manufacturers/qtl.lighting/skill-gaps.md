# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (qtl.lighting)
- TBD host q-tran.com is an alias: redirects to www.qtl.lighting in the browser (curl gets Cloudflare 403 on both). Fix here: workspace named after the final host. Pack: tbd-sites.csv should record the browser-resolved final host.
- Family-page ItemLists name 51 URLs absent from the sitemap; all were ?cat= redirect aliases of sitemap products. Fix here: captured and merged on the URL key. Pack: capture kits could resolve listing children by HEAD/redirect before a full fetch.
- Product pages are 230-400 KB: batches of 30 still fine via evaluate filename.

## 09_etim (2026-12-13)
- `group` tier marked untrusted (2/5 right): category `Architectural LED Lighting > LED Lighting Accessories > LED Brackets` propagated `EC002892` Ceiling-/wall luminaire onto mounting brackets (`L BRACKETS`, `PIVOT BRACKET`, `J BRACKETS`). Fix: require >=2 rule hits or exclude `Accessories` categories from group propagation.
