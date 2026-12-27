# Browser capture: pages from the Playwright MCP browser into the engine cache

Use the approved browser method for incomplete page data under rule 3.2. The engine then runs on
the cache with 0 live requests (`site_survey survey`, `site_playbook check --html-only`,
`_tools/run_chunks.sh`). Pages only: never open PDFs, images or files. A robots `Disallow`
path is quoted and opened only for products (rule 3.8). One isolated context per agent (rules 3.2); different agents' calls run at the same time,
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
