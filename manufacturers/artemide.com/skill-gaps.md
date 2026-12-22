# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- No sitemap (500) and lazy listings: 02 discovery = listing pages + their "Load more" form (?page=N&size=32&loadMore=true) + subfamilyChoice expansion. First expansion used series=1 for every family: 59/102 returned 500; fixed by using each grid link as stated (series 0/1/4/6/7). Pack fix: discovery step for "Load more" forms (submit the stated form fields, never click banners).
- Install guides/IES live only in a per-article modal (/en/product/modalProdotto?id=); capture.js fetches the first article's modal per product (1 extra fetch). Other articles' IES = feed request.
- capture.js regex for data-type misses (attribute order); section title is used instead. Last dropdown also holds "Download all" / "Data sheet PDF" (robots-closed): build step filters by href.
- 09_etim: `EC002892` (3/5 wrong) marked untrusted because `Recessed` group mixes downlights/spots (`Hoy Spot`) with ceiling luminaires, and `Bollard, Floor` (`Ciclope`) propagated EC002892.
