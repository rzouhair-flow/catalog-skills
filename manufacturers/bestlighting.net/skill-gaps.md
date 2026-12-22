# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting lead p5 (2026-12-13)
| issue | fix here | pack fix proposed |
|---|---|---|
| full-page goto times out (>60 s, domcontentloaded) on third-party scripts; the stale navigation later destroyed the default tab's stash and lost one 87-page crawl | host tab opened with waitUntil 'commit' on /blp/robots.txt (404), all pages by same-origin fetch; default tab re-parked on example.com before stashing | drain.sh template: park the default tab on example.com first, stash in both tabs |
| no robots, no sitemap (osCommerce) | browser BFS of category pages (crawl.js in 02 output) | none |
| documents login-gated | labels recorded in `gated`; fields page_only | feed note in scope.md |
| URL key: product_info.php?cPath=..&products_id=N lists one product under several cPaths | canonical product_info.php?products_id=N (dupcheck keeps .php queries) | none |
| per-IP view cap: osCommerce supertracker SQL error 1406 (200 page, no data) after about 78 product views per IP per hour; new cookies do not reset it | capture.js TRACKER CAP stop + st 0; 70 pages per proxy, then 60 min idle; split-3 warned | browser-capture.md: treat a 200 page with a DB error body as "not captured", never as page_only |
