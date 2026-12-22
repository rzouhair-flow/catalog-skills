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

## lighting run (fixed proxy, lead; split-4 on fixed proxy), 2026-12-13 12:22-13:20 UTC
- Stage checks: 01-05 pass, 06 pass (see each output/check.md). 07-09 not run (not in lighting scope).
- Scope: Lighting & Environmental catalog, 22 series, 72 subcategories, 1082 product pages (catalog domain row: 973 rows, 924 gap rows).
- Discovery: no sitemap, empty robots.txt; listing endpoint ProductSubcategoryItemTemplate.aspx (ps=2000) per series page = 1082 URLs, unique URL key 1082, unique sku 1082 (no variant pages share a sku).
- Capture: same-origin fetch, page + /Handlers/ResourceHandler.ashx?dID (documents are JS-built), gap 2 s, tabs 2 -> 6; 2164 requests, 0 blocks, 0 errors, 0 non-200.
- Outcomes: found 1082 (no REF: all lines new). Per field: sku 1082, name 1082, image 1082, spec sheet 1082 (287 via generated pdfhandler spec sheet), long description 984,
  specs table 300, install 599 (mg_pi_ Product Information / mg_ig_ / mg_qs_ / mg_io_; 82 via product manual fallback), certificate 167, catalog/brochure 42, IES 0.
- Install by series: Horizon 220/246, Cameo 87/344 (keypad buttons + faceplates publish none), Zum wired 84/99, Zum wireless 56/56, ILS 56/102, Shades 33/38; Locks 0/32, Cameo-Express 0/25.
- Document types (Guides & Manuals): product manual 356, Product Information sheet 309, installation guide 93, design guide 80, best practices 53 (generic, not install), quick start 50.
- Top 3 gaps: (1) ~480 accessory pages (buttons, faceplates, locks) publish no install document; (2) 167/1082 certificates (only on devices); (3) no feed: ask Crestron for a model export.
- Outputs: 06_run/output/lighting-results.csv, products.csv, models.csv, lighting-summary.json; build: python3 -I 06_run/output/lighting-capture/build-results.py.
