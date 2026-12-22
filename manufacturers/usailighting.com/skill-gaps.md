# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| # | stage | issue | fix here | proposed for the pack |
|---|---|---|---|---|
| 1 | 01/06 | Cloudflare: curl and in-page fetch() get "Just a moment" (403); page.goto passes. Old alias slugs 301 to http:// and are challenged there. | capture.js loads every page with goto in 2-6 tabs of the host context; http:// redirect challenges recorded as redir_challenge (not a block), no 30 s wait. | browser-capture.md: a goto-mode capture template next to the fetch one. |
| 2 | 03 | site_survey found 0 product pages in 22 cached model pages (server HTML without product markers). | fields proven by walk-through + capture.js; 05 replayed by the browser capture. | site_survey: accept a `--product-selector` (here `#product-downloads`) to mark product pages. |
| 3 | 06 | Playwright server keeps no state between browser_run_code_unsafe calls; long batch code is echoed on every call. | def.js stores the capture source in the default tab (window.__usaiSrc); batches are one line that evals it. | browser-capture.md: document this pattern. |
| 4 | 06 | meta description attribute broken at an inch mark (content="... 4" round ..."). | extract rebuilds it from the stray attribute names. | - |
