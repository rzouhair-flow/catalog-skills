# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| sample-1 | 01_scope | browser_run_code_unsafe | Complete stage check | HTTP 200 serves a JavaScript shell with no catalog links; headless Playwright MCP requires approval and approvals are disabled | https://linearsolutionsinc.com/ | Run the headless browser stage with the required MCP authorization |
| sample-2 | 02_discover | scrape.py --discover-only | Discover standalone product pages | HTTP found 0 URLs. Visible Playwright found one PVC Elbows family with 40 orderable rows and no links to child pages. Offline family_explode recovered all 40. | https://linearsolutionsinc.com/products/PVC%20Elbows | Add a family-only completion route for scoped catalogs that publish orderable variants in a single family table |
| sample-3 | 02_discover | browser capture/import | Replay the rendered family HTML | HTTP 200 was an app shell and the initial browser render only showed a heading. Waited for the SKU table, then captured and imported one rendered page. | https://linearsolutionsinc.com/products/PVC%20Elbows | Add HTML-directory input and capture readiness based on rendered product fields |
| sample-4 | 03–06 | site_survey, site_playbook and family_explode | Replay a single in-scope family and its 40 plain table codes | The stock checks assume at least 25 survey and 12 unseen pages, and playbook children values expect links or embedded JSON. Used the full one-page population, verified 12 SKU rows, and ran family_explode offline for the exact child ledger. | https://linearsolutionsinc.com/products/PVC%20Elbows | Add small-population checks and native child-code replay for plain table cells |

| sample gap2 2026-12-12 | Family pages publish one sheet in `div.category-resources`; no engine replay maps a family-level PDF to its exploded child rows, so gap2-results.csv was built with a one-off BeautifulSoup parse over the cached rendered HTML. | Add a `family_resources` route to family_explode (spec/install/cert links copied to every child row, flagged family-level). |
