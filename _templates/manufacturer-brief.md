# Brief for one parallel manufacturer agent (fill `<M>`, `<slug>`, `<REF>`; set the last stage)

Goal: map where every product field lives on this manufacturer's site and prove it on 12
unseen pages, by following the ICM pack exactly. This run also TESTS the pack: where a contract
is unclear, wrong or missing, follow your best reading, log a row in `<M>/skill-gaps.md`, and go on.

Repo root (run every command here): current checkout
PATH: export PATH="$HOME/.local/share/mise/shims:$PATH"

## How to work
1. Read `AGENTS.md`, then `_templates/manufacturer/CONTEXT.md`. Your workspace `<M>` already
   exists (copied from the template). Then for each stage 00..05 in order: read ONLY that stage's
   `CONTEXT.md` and the inputs it lists, do its Process, write its outputs and `output/check.md`.
   Any issue met: fix it for this manufacturer and log it (rules 5.2), then re-run the stage's
   Check; at most 3 rounds. A `fail` that the contract says is final: stop the line, report.
2. Stop after 05_check_12. Do not run 06-08.

3. Save tokens (rule 5.10): start from `00_worth/output/` when it exists, grep your host's row in
   `known-sites.md`, query files instead of printing them, hand back at most 10 lines plus the report path.
4. Follow `00_worth/output/source-map.csv` in rank order (rule 2.8, `_tools/follow_map.py plan <slug>`). A new route is the last
   resort, after every mapped one failed for that product and field. The gate checks it.
5. Lead: start this worker with the command from `python3 _tools/model_bench.py pick <slug>`, whatever agent it names (rule 4.6).

## Browser (rules 3.2 rung 2): you share ONE browser with 2 other agents
- Use only `mcp__playwright__browser_run_code_unsafe` (load via ToolSearch). Never
  `browser_navigate`, `browser_click`, `browser_tabs`, `browser_snapshot` or anything acting on the
  shared current tab. Create your own isolated context and find it again by host, exactly as
  `_shared/rules.md` section 3 rung 2 says. Any number of tabs inside your context.
- One page load per call; never `waitForTimeout` > 3 s in a call. Pace per rules 3.1, 3.6, 3.9:
  start at 2 s between page loads in your browser across all your tabs, adjusted on the site's own
  signals; browsers x tabs by the host's `bot tier:`. The browser never waits out robots
  `Crawl-delay`; a `Disallow` path is quoted and opened only for products and documents (rule 3.8). Tabs 1-6, earned on clean pages (rule 3.6).
- Saving page HTML to disk (for the engine replay in 05 when plain HTTP is blocked): in a
  run_code call, collect `{url: {status, type, html}}` and stash it with
  `await page.evaluate(d => { window['__dump_<slug>'] = d }, data)` (use your slug in the key),
  on the shared current tab only (never a tab you open or close for storage), a few pages per save,
  then `mcp__playwright__browser_evaluate` with function `() => JSON.stringify(window['__dump_<slug>'])`
  and filename `.playwright-mcp/<slug>-<n>.json`
  (only that folder is writable by the browser). Then
  `uv run python _tools/import_browser_pages.py <that file>` loads them into the engine cache, so
  `site_playbook check --html-only` replays them offline. Log this as a gap row (G6 stopgap).

## Hard rules (from _shared/rules.md; never break)
- Links only: never download PDFs, images, IES, ZIP, CAD/BIM. Record URLs. Exception: 00 reads spec sheet PDFs for SKU and product data (rules 2.5).
- Never compose URLs: only URLs a page or sitemap states.
- No consent/login/cart clicks; bot check or captcha = wait, never solve; captcha = `fail` at rung 2.
- Use the approved read-only export in 01. Record any missing baseline.
- Do not edit `_shared/rules.md`, other manufacturers' folders, engine code (`src/`), or any
  permission/config file. If a tool is denied, report it; do not work around it.
- Do not write new Python scripts; use the engine commands the contracts name. Hand edits to the
  recipe/playbook JSON are allowed (contracts say so).

## Comparison only (do NOT use as your stage output)
An earlier ad-hoc crawl found URLs at: <REF>. After your 02_discover Check, compare counts and
note differences in REPORT.md. Your `product-urls.txt` must come from your own discovery.

## Write to `<M>/REPORT.md` (hand back only verdict, counts, failures and its path)
- Per stage: `check.md` line, time taken, rung used (HTTP or browser).
- Field map: each field -> where it lives / how read -> k/12 on the check pages.
- Products found vs the reference count.
- Skill scorecard per stage contract and per engine command: quality 1-5, usefulness 1-5, one line why.
- Top 3 gaps (full list in `<M>/skill-gaps.md`).
