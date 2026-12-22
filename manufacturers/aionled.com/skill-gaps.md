# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (lead p4)
- 02: 76 "Asteri by Aion LED" profile pages exist only as iframe popups (data-src) in the /products/housing.html grid: not in sitemap.xml nor the menu. Fix applied: parse the listing grid (listing-housing.csv). Gap: discovery has no step for popup/data-src product pages.
- 02: sitemap.xml lists /products/wt402|wt801|wt802.html = 404 (stale) and 92 old /specs/aionled-*.pdf names; live PDFs are /specs/AionLED_*_ProductData.pdf.
- 01: bare curl UA = 406 (mod_security); a browser UA works for sitemap. capture.js counts 406 as BLOCK.
- drain.sh: 404 lines count as done (never reload a dead page); html-<NNN>.json kept so build_results.py re-parses without reloading.
