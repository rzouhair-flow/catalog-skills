# Spec resolve: browser ladder mechanics

The ladder and its limits are rules 3.2-3.5 in [rules.md](../../../../_shared/rules.md); per-host
results are in [known-sites.md](../../../../_shared/known-sites.md). This file keeps only how
each rung is switched on.

| Rung | How |
|---|---|
| 1 Plain HTTP | the resolver with the pack's headers (default) |
| 2 Visible browser, kept profile | `--browser-fallback` (`fallback_browser()`): MCP browser in a harness, Python Playwright elsewhere. Also for JS-built document tabs: render, click the tab, read the links |
| 3 User-supplied proxy | save once, outside git: `uv run python -c "from catalog_skills.domain_memory import save_proxy_config as s; s('<host:port:user:pass>')"` (-> `runs/_cache/proxy.json`) or set `CATALOG_HTTP_PROXY`; used only by `fallback_browser(use_proxy=True)` or `CATALOG_BROWSER_PROXY=1`. Logs use `redact_proxy_url` |

A JS `alert`/`confirm` blocks MCP tools: dismiss it with `browser_handle_dialog`, then treat the
page as failed if the dialog reports a load error.
