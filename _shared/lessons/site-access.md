# Lessons: Site access, blocks and pace

Blocks, browsers, tabs, profiles, pace and HTTP status.

- Separate discovered URLs from attempted detail requests. John Beck Steel exposed 22 collection links and returned HTTP 429 on the first pilot detail request. Track attempts independently before reporting coverage.
- Fairness matters when one manufacturer has thousands of candidates: throttle each host and share network slots across site tasks. Preserve page checkpoints before restarting.
- Blocked != blocked (example, 2026-12-09): te.com 403'd a bare curl but serves the resolver's browser-like headers; ABB served page 1 to Python Playwright then refused, while the Playwright MCP headed browser passed. Rule: diagnose with the pack's own fetcher, then `--browser-fallback` / `family_explode --render` (headed MCP, kept profile). Never call a site's internal API directly to get round a block — ask.

## Parallel browsers shared one profile
- Failure: TE and Artika checks ran together; both opened runs/_cache/browser-profile; one got navigation errors on every page.
- Rule: a locked profile (SingletonLock) -> the next browser gets browser-profile-<pid>. Capacity counts RAM, not shared folders: check shared state too.

## Slow replay: repeated clicks + MCP one-tab browser
- Failure: 6 fields each re-clicked the same Hubbell tab (+2 s each) and every page also pulled ~1 MB HTML over MCP: ~27 s/page, 11 h estimate.
- Rule: a click runs once per page; never read page HTML the steps don't use; for bulk replay use `--tabs N` (one Chromium, Playwright direct, N tabs). 12 pages: 65 s/5 -> 18 s/12.

## "Unmatched" is not one thing: record the HTTP status
- Failure: 1,775 nVent rows read as "no variant matched"; I called them category pages from 2 samples. Most are 404 dead links in the source data (e.g. /caddy/products/air-duct-support-attachment-0); some are real category pages.
- Rule: every unmatched page keeps its HTTP status (404 = dead source link, 200 = layout/category). Sample at least 20 across the set before naming a cause.
- Headless: TE + nVent refuse it; Hubbell accepts. Tab mode stays headed, window minimized once, tabs reused (no focus steal per page).

## Raised parallelism on a site that had blocked us, without a small test
- Failure: switched nVent to 2 tabs to save time; 42/50 pages hit bot checks (r03). Same batch at 1 tab: 50/50 matched.
- Rule: a site that ever returned 403 / a bot check stays at 1 tab. Any speed change is tested on 10 pages first and the result read before the next batch.
