# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | Thermostats and daylight-only sensors do not classify as `EC000133` movement/presence detectors | Thermostat with occupancy sensor hit `EC000133` and propagated across `climate-control/thermostats`; daylight sensor inherited `EC000133` (3/5 `EC000133` OK) | `manufacturers/crestron.com/09_etim/output/spot-check.md` | Exclude `thermostat` from `EC000133` occupancy-sensor rules and do not propagate `EC000133` to daylight-only sensors |
| G2 | 05_check_12 | `catalog_skills.site_playbook check --html-only` | Read `#doc-stage` document links (`spec_sheet`, `installation`, `manual`, `drawing_cad`, `certificate`, `catalog`) over rung 1 plain HTTP | Raw server HTML leaves `<div id="doc-stage"></div>` empty; documents come from `GET /Handlers/ResourceHandler.ashx?dID=<document_id>` (HTTP 200 over plain HTTP), but playbook `goto` only follows literal URLs, not URL templates from an extracted integer `data-id` | `https://www.crestron.com/Products/Catalog/Lighting-and-Environmental/HTT-Wireless-Button-Panel/Keypad-Buttons/B10-BTNW-T_5_BLANK` | Support parameterized `url_template` in `goto` (or a `fetch_inject` step) in `site_playbook_html.py`; here fixed by fetching `ResourceHandler.ashx?dID=<document_id>` over rung 1 plain HTTP (2 s delay), injecting into `#doc-stage` via `import_browser_pages.py`, and replaying `--html-only` |

## lighting lead p2 (2026-12-13)
- No sitemap and an empty robots.txt: discovery came from the catalog listing endpoint (series page script ids ->
  ProductSubcategoryItemTemplate.aspx, ps=2000). Fix for the pack: 02 contract should name "listing endpoint behind a
  JS category page" as a discovery source when no sitemap exists.
- Documents are JS-built (ResourceHandler.ashx?dID): a plain page fetch misses all documents. Fixed here: capture.js makes
  2 requests per line (page + handler). Pack fix: 03 survey should diff fetch HTML vs rendered DOM on the documents panel.
- Page HTML is not dumped to runs/_cache (280 KB x 1082 pages per batch return); res-*.json keep every document row
  (section, type, title, URL), so classification can be re-derived without reloading.
