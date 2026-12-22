# Skill gaps: liton.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 01/02 | capacity --want browser=1 | a browser slot for a Cloudflare host | browser=0 (budget_gb 0.7-0.9) for 25+ min; host not started | https://liton.com/ | queue liton.com for a run when RAM frees (or reuse an already-open MCP browser context) |
| G2 | 02 | engine discovery | product URLs | rung 1 blocked; no sitemap; collection walked in browser (listing a.heading + a.product-item-link) | https://liton.com/featured-collections1/coloronix-rgb-w-lighting.html | browser listing walk is manual; pack: a browser discovery recipe |
| G3 | 03-06 | import_browser_pages (G6) | engine HTML dir | 48 pages captured in 5 batches, imported | - | G6 stopgap |
| G4 | lighting A | 05 check `--cache-only` on gap pages | cached HTML of the 48 gap pages | runs/_cache/spec-resolve holds 0/48 (01-06 ran on another machine); description/catalog cannot be re-extracted offline | - | carry runs/_cache (or the import dumps) with the workspace, or re-capture after cool-down |
| G5 | lighting browser | playwright_proxy fixed proxy, rung 2 | collection page loads after one reload (as 2026-12-11) | Cloudflare managed challenge 403 "Just a moment", held after 1 reload + 40 s; host stopped (D9) | https://liton.com/featured-collections1/coloronix-rgb-w-lighting.html | cool down 45 min, retry same proxy at 1 tab; if it holds again, ask Liton/sample for a product feed (ask-for-feed) |
