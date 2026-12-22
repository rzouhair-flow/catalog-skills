# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
| # | Issue | Fix here | Proposed for the pack |
|---|---|---|---|
| 1 | /us/sitemap.xml lists categories only; 188 of 285 families are reachable only via "Choose a family" links on product pages | BFS over sibling links in 02 (in-page fetch, 2-2.5 s) | 02: follow same-pattern sibling links on product pages when the sitemap has no product URLs |
| 2 | SvelteKit page: parts table and downloads built client-side | capture the two JSON APIs the page calls (family + items) instead of loading pages; page HTML fields captured once in 02 | browser-capture.md: "API capture" variant when the page's own XHR returns the fields |
| 3 | 2 URLs with a space (`doc120-ft-tw led-mod`) linked raw and as %20 | URL key = %20 form, one line | dupcheck: normalise percent-encoding in URL keys |
| 4 | 09_etim: `pole-mounted` street luminaires inherited EC002892 from dual pole/wall text, and `ceiling` recessed/surface luminaires inherited EC001743 from 3 pendant-mount variants (`EC002892` 4/5 wrong, `EC001743` 4/5 wrong) | marked `EC002892` and `EC001743` untrusted in `09_etim/output/spot-check.md` and `check.md` | tighten wall-luminaire rule against "pole mounted" and skip group propagation on mixed `ceiling` categories |
