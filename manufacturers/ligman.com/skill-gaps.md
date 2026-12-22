# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting lead p5 2026-12-13
- No product sitemap and no engine listing crawler: wrote 02_discover/output/lighting-disc/crawl.js (in-tab fetch BFS). Fix for pack:
  a `listing_crawl` engine step (category -> range -> model) with per-page save.
- First crawl run hung 30 min (fetch without timeout, results saved only at the end; MCP idle limit 1800 s aborted it).
  Fixed here: 90 s AbortController + save each page into window state. Pack fix: every in-tab fetch loop gets both.
- Server answers in 5-90 s per page (no block): pace gap 2.5-4 s, 3-6 tabs; 8 timeouts in one cluster -> gap +500, tabs 4 -> 3.
- Hand-off during an in-flight batch (rule 3.10): the batch closure cannot be told to stop. Fixed here by wrapping window.fetch in
  the host tab to reject the handed-off URLs (skip-530-599.js). Pack fix: capture.js reads a window.__skip set before every fetch
  and does not count skips as slow signs.

## 09_etim (2026-12-13)
- `rule` tier marked untrusted (0/2 right) and `group` tier marked untrusted (2/5 right): a single false rule match on `Flush-mounted ceiling rose (Ø100 mm) A80021` (`EC002892`) propagated across the entire 897-row `Discontinued` category (including colour filters, rod suspensions, and cluster projectors), and `Post top luminaire base` matched `EC000062`. Fix: exclude accessory words (`base`, `ceiling rose`) from luminaire rules and never group-propagate inside `Discontinued` categories.
