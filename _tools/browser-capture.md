# Browser capture: pages from the Playwright MCP browser into the engine cache

## F10 capacity trials

For each width `N`, prepare a CSV headed `url,sku,name` with exactly N distinct approved URLs from products.txt. Use independently checked SKU and product name values. Use one tab per browser. Set `M` to the workspace and `GAP` to zero unless explicitly requested.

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

For a qualified Obscura host, use one pool for the complete eligible inventory. From the repo root set `M` to the manufacturer workspace, `TABS` to the requested tabs per browser and `GAP` to zero unless explicitly requested. Use separate eligible URL files per trial during F10. Exclude denied and deferred URLs on resume.

```sh
BROWSERS=$(.venv/bin/python _tools/host_capacity.py "$M") || exit 1
.venv/bin/python _tools/browser_pool.py --engine obscura --browsers "$BROWSERS" --tabs "$TABS" --gap "$GAP" --urls "$M/02_discover/output/product-urls.txt" 2>> "$M/06_run/output/capture.log"
```

The pool launches isolated browsers together and shares pending pages among tabs. Start independent work immediately. Honor 429 and Retry-After. Compare active loads with targets in capture.log every 15 minutes. Recheck failures before resuming. Use the approved cache-only recipe for replay.

## Visible MCP fallback

For incomplete captures run the same pool command with `--engine visible` and an eligible URL list. Each worker owns its MCP session. Save evidence and check it before import. Preserve 429 and Retry-After across fallback. Never reassign authentication failures or challenges to another route.

## ABB Obscura batch

From the project root, replay a saved ABB batch without network access. Use a fresh output directory each time. The Air has a local sample under ignored `runs/abb-obscura`. Saved pages use zero-based input order.

```sh
d=runs/abb-obscura
.venv/bin/python -m catalog_skills.abb_capture "$d/inputs.csv" "$d/check-$(date +%s)" --replay "$d/pages"
```

For live work, complete ABB discovery and the normal stage, approval and capacity checks first. Use direct and any enabled fixed proxies. Supply each proxy through `CATALOG_HTTP_PROXY_N` or the matching macOS Keychain service `catalog-proxy-N` under account `catalog`.

```sh
.venv/bin/python -m catalog_skills.abb_capture runs/abb-obscura/distinct-products.csv runs/abb-000000 --offset 0 --limit 1000 --live
```

Use distinct ABB product rows with `sitemap_product_id,sitemap_url`, `sku,url` or `id,url`. Share eligible work across approved routes. Keep retries on the original route. Explicit scheduling settings override defaults.

Check `attempts.csv` and `pending.csv` before continuing. Exit 1 means unresolved rows. Exit 2 signals a stop or invalid setup. Apply rule 3.3 to the affected scope. Only exact dual-ID matches enter `products.csv`. Only explicit ABB Etim10 codes in the local taxonomy enter `etim10.csv`. Review inactive items separately. No raw pages or credentials are written.
