# Browser capture: pages from the Playwright MCP browser into the engine cache

## F10 capacity trials

For each width `N`, prepare a CSV headed `url,sku,name` with exactly N distinct approved URLs from products.txt. Use independently checked SKU and product name values. Use one tab per browser. Set `M` to the workspace and `GAP` to the permitted seconds between starts.

```sh
OUT="$M/00_worth/output"
.venv/bin/python _tools/browser_pool.py --engine obscura --browsers "$N" --gap "$GAP" --urls "$OUT/capacity-$N.csv" --trial-out "$OUT" 2>> "$OUT/capacity.log"
```

Each trial makes fresh navigations and saves capacity-N.json. Every worker must return HTTP 200, show the expected name in the rendered body and the SKU there or in a single exact publisher .product_meta .sku label and overlap every other worker between navigation start and DOMContentLoaded. Review remaining required fields against the sample. Record timing and failures in worth.md. Stop increasing on failure. Honor site holds before resuming.

Save capacity.json under rule 3.7. Each trial entry contains only its browser count, e.g. `{"browsers":1}`. The validator recomputes results from observed text, timestamps and reference CSVs. For visible MCP fallback collect the same evidence per isolated session in one clock domain. A trial file contains `engine` and a `loads` array with zero-based `worker`, `url`, epoch seconds `start`, `end`, HTTP `status`, observed `sku` and `name` snippets and `result` (verified, timeout, rate_limit, block or incomplete).

Obscura output enters the replay cache only after server shutdown and a clean panic check. After incomplete HTTP, the Obscura pool automatically retries rendering failures through isolated visible Playwright MCP sessions. A panic discards the staged batch. An incomplete identity trial repeats the full width. Access holds prevent fallback. Save stderr to `00_worth/output/fallback.log` for F9.

If offline extraction still finds missing fields in successfully cached HTML, put just those permitted pages in `incomplete.txt`. Refresh them and rerun the same extraction and field checks. Explicit visible capture refreshes even cached pages.

```sh
.venv/bin/python _tools/browser_pool.py --engine visible --urls incomplete.txt --browsers "$N" --gap "$GAP" 2>> "$OUT/fallback.log"
```


## Parallel capture

For a qualified Obscura host, use one pool for the complete eligible inventory. From the repo root set `M` to the manufacturer workspace, `TABS` to the requested tabs per browser and `GAP` to the permitted host start interval. Use separate eligible URL files per trial during F10. Exclude denied and deferred URLs on resume.

```sh
BROWSERS=$(.venv/bin/python _tools/host_capacity.py "$M") || exit 1
.venv/bin/python _tools/browser_pool.py --engine obscura --browsers "$BROWSERS" --tabs "$TABS" --gap "$GAP" --urls "$M/02_discover/output/product-urls.txt" 2>> "$M/06_run/output/capture.log"
```

The pool launches isolated browsers together and shares pending pages among tabs. Use a zero gap only for simultaneous starts allowed by the host. Compare active loads with targets in capture.log every 15 minutes. Recheck failures before resuming. Use the approved cache-only recipe for replay.

## Visible MCP fallback

For incomplete HTTP data, use [Obscura setup](../setup/START-HERE.md) and rule 3.2. Stop on refusal. The engine then runs on
the cache with 0 live requests (`site_survey survey`, `site_playbook check --html-only`,
`_tools/run_chunks.sh`). Pages only: never open PDFs, images or files, never a robots `Disallow`
path. One isolated context per agent (rules 3.2); different agents' calls run at the same time,
one agent's calls run in order.

1. **What is left**: `uv run python _tools/import_browser_pages.py --missing <urls.txt> > <todo.txt>`
   (resumable: cached pages are skipped).
2. **Capture a batch of up to 10 pages** in one `browser_run_code_unsafe` call (Codex or older
   servers: `browser_run_code`). Fill `URLS`, `<host>`, `<slug>`, `TABS` (rule 3.6, start at 1):
   ```js
   async (page) => {
     const URLS = [/* up to 10 lines of todo.txt */], HOST = '<host>', KEY = '__dump_<slug>';
     const TABS = 1, GAP = 2000;  // GAP: min ms between page loads of this host, all tabs (rule 3.1: start 2 s, adjust on site signals)
     const b = page.context().browser();
     let c = b.contexts().find(c => c !== page.context() && c.pages().some(p => p.url().includes(HOST)));
     if (!c) c = await b.newContext();
     while (c.pages().length < TABS) await c.newPage();
     const tabs = c.pages().slice(0, TABS), out = {}, log = [];
     const isOutage = html => false; // Replace only with the exact maintenance signature verified in F8.
     for (let i = 0; i < URLS.length; i++) {
       const t0 = Date.now(), p = tabs[i % tabs.length];
       const r = await p.goto(URLS[i], { waitUntil: 'domcontentloaded' }).catch(() => null);
       await p.waitForTimeout(1500);
       const html = r ? await p.content() : '';
       const st = r ? r.status() : 0;
       const retryAfter = r && r.headers()['retry-after'];
       const blocked = retryAfter != null || [401, 403, 429].includes(st) || /Just a moment|cf-chl-|been blocked|Attention Required!|captcha-delivery|px-captcha/i.test(html.slice(0, 20000));
       const deferred = !blocked && ([0, 502, 503, 504].includes(st) || (st === 200 && isOutage(html)));
       log.push(`${st}${blocked ? ' BLOCK' : deferred ? ' DEFER' : ''} ${URLS[i]}${retryAfter != null ? ' Retry-After=' + retryAfter : ''}`);
       if (blocked) break;
       if (!deferred && st === 200) out[URLS[i]] = { status: 200, type: 'text/html', html };
       const wait = GAP - (Date.now() - t0); if (wait > 0) await p.waitForTimeout(wait);
     }
     // The shared current tab can be replaced while a batch runs (gap G11): pick the stash tab now.
     const stash = !page.isClosed() ? page
       : (b.contexts()[0].pages().find(x => !x.isClosed()) || await b.contexts()[0].newPage());
     await stash.evaluate(([k, d]) => { window[k] = Object.assign(window[k] || {}, d); }, [KEY, out]);
     return log.join('\n');
   }
   ```
   Apply rule 3.3 to `BLOCK` and Retry-After before resuming. Checkpoint each `DEFER` on its original
   route. Confirm a transient cause before retrying. Review unknown failures. Apply the host's F8
   maintenance-page check to HTTP 200 bodies before caching. Other workers continue within shared limits.
   A 404 is a dead source link: note it, do not retry.

   **Cheap pages (rules 3.11 item 5), preferred once a host tab is open:** load each URL with a
   same-origin `fetch()` inside that tab (same browser, cookies and proxy; no images, scripts or
   render), about 4x faster per page (Southwire: 2.4 s vs 5.6 s+). First compare 3 pages: the fetched
   HTML must carry the same fields as a loaded page (a JavaScript-built page does not: keep `goto`).
   In the batch above replace the lines from `const r = await p.goto` through `const retryAfter` inclusive with:
   ```js
   const o = await p.evaluate(async u => {
     const ac = new AbortController(), to = setTimeout(() => ac.abort(), 45000);
     try { const r = await fetch(u, { credentials: 'include', signal: ac.signal, headers: { accept: 'text/html' } });
           return { st: r.status, html: await r.text(), retryAfter: r.headers.get('retry-after') }; }
     catch (e) { return { st: 0, err: String(e) }; } finally { clearTimeout(to); }
   }, URLS[i]);
   const st = o.st, html = o.html || '', retryAfter = o.retryAfter;
   ```
   `p` must be a tab already on `<host>` (same origin). A timeout raises the gap one level (rule 3.1);
   the gap and tab rules stay the same. Worked example: `manufacturers/southwire.com/06_run/output/gap2-capture/solo/capture-fetch.js`.
3. **Save right after each batch** (`browser_evaluate`, function
   `() => { const k = '__dump_<slug>'; const d = JSON.stringify(window[k] || {}); delete window[k]; return d; }`,
   filename `<the MCP session's working folder>/.playwright-mcp/<slug>-<n>.json`; only that folder is writable).
   The save reads the current tab: if it returns `{}` while the batch log showed 200s, the stash
   tab changed; recapture that batch (log it).
4. **Import**: `uv run python _tools/import_browser_pages.py <that file>`; delete the dump after.
5. Repeat 2-4 until `--missing` prints nothing, then run the stage's engine command as written.
   After the tier's clean-page count (rules 3.6, 3.9) raise `TABS` by one (max 6); log the count per batch.

Never close or reuse a tab or context that is not yours; close your own context when done.
One skill-gaps row per run that uses this (G6: no `--html-dir`).

## ABB Obscura batch

From the project root, replay a saved ABB batch without network access. Use a fresh output directory each time. The Air has a local sample under ignored `runs/abb-obscura`. Saved pages use zero-based input order.

```sh
d=runs/abb-obscura
.venv/bin/python -m catalog_skills.abb_capture "$d/inputs.csv" "$d/check-$(date +%s)" --replay "$d/pages"
```

For live work, complete ABB discovery and the normal stage, approval and capacity checks first. Enable two approved fixed proxies in setup. The command uses `CATALOG_HTTP_PROXY_1` and `CATALOG_HTTP_PROXY_2` or the matching macOS Keychain services `catalog-proxy-1` and `catalog-proxy-2` under account `catalog`. No direct fallback.

```sh
.venv/bin/python -m catalog_skills.abb_capture runs/abb-obscura/distinct-products.csv runs/abb-000000 --offset 0 --limit 1000 --live
```

Use distinct ABB product rows with `sitemap_product_id,sitemap_url`, `sku,url` or `id,url`. The first pass shares work between both routes with up to 35 slots each. One deferred render per transient failure uses the original route, up to five slots each. Setup capacity, `CATALOG_DOMAIN_LIMIT` and a shared minimum two-second start gap apply across routes. Use `DELAY` for longer waits.

Check `attempts.csv` and `pending.csv` before continuing. Exit 1 means unresolved rows. Exit 2 signals a stop or invalid setup. On denial, stop all work for ABB. Only exact dual-ID matches enter `products.csv`. Only explicit ABB Etim10 codes in the local taxonomy enter `etim10.csv`. Review inactive items separately. No raw pages or credentials are written.
