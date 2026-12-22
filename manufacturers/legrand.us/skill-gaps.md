# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| # | stage | issue | fix here | proposed for the pack |
|---|---|---|---|---|
| 1 | 02 | Product sitemap capped at 1024 URLs for all of legrand.us (only 249 lighting controls); robots Visit-time 0400-0845 UTC forbids plain-HTTP discovery outside the window | listing pages with brand facet `productBrand:Wattstopper`, pageSize=100, fetched in the browser; sitemap read in the browser | 02 contract: treat a sitemap of exactly 1000/1024 URLs as capped and require listing pages |
| 2 | 02 | Category mixes brands (Vantage, On-Q) with the gap brand | brand facet listing; capture records gtm brand per page | discovery records brand facet when the listing exposes one |
| 3 | 06 | Color/kit variants (e.g. lmls-400-u, -l) not in listing, only on product pages | capture.js records `variants`; second wave after merge | - |
| 4 | 06 | browser_run_code_unsafe has no fs/import and no persistent globalThis; long URL arrays echo per call | store fn source + URL list on the stash tab window once, eval per batch (lg-store*.js) | add a stash-tab runner to _tools/browser-capture.md |
| 5 | 06 | catalog-gaps.csv holds counts only, no row-level URLs/SKUs | report per-field found counts | export gap rows (sku, product_url) per domain into by-host/<host>.json |

## 09_etim (2026-12-13)
- `group` tier (3/5 right) and class `EC002892` (0/5 right) marked untrusted: group propagation inside `Lighting Control Panels > Accessories` and `Lighting Control Panels` assigned `EC002892` Ceiling-/wall luminaire onto control panel retrofit kits, enclosures, and switch button trim color kits, and `In Fixture Sensors` propagated `EC000133` onto sensor cables. Fix: block group propagation inside `Accessories` categories and guard `EC002892` against control-panel/kit terms.
