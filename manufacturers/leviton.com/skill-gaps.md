# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| date | stage | issue | fix here | proposed for the pack |
|---|---|---|---|---|
| 2026-12-13 | 01 | fixed proxy browser: ERR_TIMED_OUT x7 on leviton.com and birchwoodlighting.com (Leviton Fastly edge), example.com 200 | 01-05 done over plain HTTP rung 1 (200, no challenge); splits go to proxies that reach the host | rules 3.2: a proxy whose IP the edge silently drops (timeouts, no block page) needs its own status: "unreachable on pN", not BLOCK |
| 2026-12-13 | 02 | sitemap locs with spaces (6) and a case duplicate (16r34-bW) | encoded %20, deduped on URL key | discovery: encode spaces, dedupe on URL key |
| 2026-12-13 | 06 | 690 KB pages x 18.6k = 13 GB HTML | capture.js parses in page, keeps records only, no dump/import | browser-capture.md: no html dump above ~200 KB/page on big hosts |

| 2026-12-14 | 09_etim | Lighting rules in `_shared/etim-rules/` (Flush Mount, Pendant, Bollard) fire on receptacles, submeters, EV chargers; the group tier spreads them to whole categories | Leviton run with no rules (`runs/lighting-gaps-2026-12-13/etim-09/rules-none`); guarded copy drafted in `etim-09/rules-leviton` (luminaire rules exclude electrical words) | fold the electrical-word exclude into `_shared/etim-rules/` |
| 2026-12-14 | 09_etim | Shortlist (`etim_local.shortlist`, CORE_ELECTRICAL) never offers wiring-device classes: domestic switch, cover plate, plug, data socket/jack, cam-type connector, pin & sleeve plug; 9,382 Leviton products voted none | open | add a CORE_WIRING_DEVICES list, then `ballot --redo-none` + re-vote on leviton.com |
| 2026-12-20 | 04_playbook | `site_playbook check` silently filters out `https://www.leviton.com/en/products/<SKU>` URLs (32 in `leviton.com.csv`, 301 -> `leviton.com/products/<sku>`) when `site` is `https://leviton.com` | logged; 3/3 `leviton.com` learned URLs replayed via `site_playbook`, `www.` redirect verified in browser (`goto`) | accept apex/`www.` host aliases in `site_playbook` URL filter |
| 2026-12-20 | 05_check_12 | `held-out-12.csv` stratified uniformly by URL path prefix collapsed 9,996 `/products/<sku>` URLs (96.8%) into 1 bucket and filled 12/12 held-out slots with non-product URLs (9 category/solutions listings, 1 LED compatibility tool, 1 soft-404, 1 direct `.pdf`); passing `.pdf` to `site_playbook --html-only` risks downloading a file (rule 2.1) | excluded `.pdf` before `site_playbook check --html-only` (11/11 HTML unmatched); kept Dec 13 `05_check_12/output/check.md` intact and wrote gap check to `05_check_12/output/gap-held-out-12*` | weight held-out sampling by URL count (exclude PDFs/media); make `site_playbook --html-only` skip `.pdf`/media URLs without fetching |
| 2026-12-20 | 05_check_12 | G6: no `--html-dir` flag on `site_playbook`; captured pages in `browser` (`browser_run_code_unsafe`) and imported via `_tools/import_browser_pages.py` | imported 4 learned + 11 held-out HTML pages cleanly (`page_and_robots_requests: 0`) | add `--html-dir` to `site_playbook` |
| 2026-12-20 | 06_run | Dec 13 `lighting-capture/capture.js` image regex `!/logo\|banner/i` rejected real product photos named `*LED Advanced Logo.jpg` (28 SKUs incl. `DSL01-1LW`, `TSL01-10W`), and `install` folder check ran before `Product Bulletin` title check | re-fetched 116 missing-image + 9 missing-desc canonical pages on `browser` with tightened `BAD_IMG` regex and title-first spec doc typing (`gapfill-capture/capture.js` + `build-results.py`) | keep image reject lists narrow (`placeholder\|dummy_\|site-logo`) and match doc title before DAM folder |
