# Report: <slug>

Filled from the stage outputs only; every number names the file it came from.

| Stage | check.md |
|---|---|
| 01-08 | paste `uv run python _tools/gate.py --status <M>` |

- **Hosts and brands:** from `01_scope/output/scope.md`.
- **Playbook check:** k/12 per field from `05_check_12/output/report.json`; value check from `values.md`.
- **Products found vs baseline:** replayed pages and matched variants from `06_run/output/`; baseline rows in `01_scope/output/rows.csv`.
- **Field coverage:** per field from `06_run/output/c###.json` reports.
- **Documents:** `07_links/output/summary.json` `documents_by_type`.
- **Findings:** `08_verify/output/quality.json`; untrusted rules from `spot-check.md`.
- **Blockers and gaps:** failed checks and [skill-gaps.md](skill-gaps.md) rows.
- **Next step:** one line.

There is no engine command yet that flattens the replay JSON into `products.csv` /
`documents.csv` / `families.csv`: hand over the chunk
JSONs, `.families.csv` and `.agent-tasks.jsonl` files instead of writing a converter.

## sample gap2 run (fixed proxy)

2026-12-12, about 18:22-18:24 UTC (about 3 min), playwright_proxy (CATALOG_PROXY_N=3), 1 tab. Blocks: 0 (1/1 page 200). New workspace; 01-05 brief on the REF page.

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 1 url (site redirect /product/ehl/ -> /product/ehlb-residential-wall-heater/) |
| 03-05 | pass flagged (1 REF page) |
| 06_run | pass 1/1 |

- REF rows: 1 (EHL, no_spec_sheet). Outcome: found 1.
- Filled: spec sheet 1/1 (EHLB-TSL), install guide 1 (EHLB-IOM), certificate 0 ("CSA certified" text only), image 1.
- Top gaps: 1. EHL now sold as EHLB (redirect + body text "EHL wall heater"); stored SKU may need the B. 2. no certificate document. 3. none else.
