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

## lighting run (fixed proxy)
- Stages 01-05 pass, 06 pass. Bot tier open (WordPress/Divi, Yoast robots open, no challenge). 2026-12-13 14:25-14:35 UTC, about 10 min.
- Discovery: sitemap_index 9 children; page-sitemap 96 URLs -> 77 pages captured: 56 product/series pages, 21 listing/support pages
  (category listings, coming-soon x2, brochures-sell-sheets, design-tools, datasheets). Listing links vs sitemap: every listing link is in
  the sitemap or an alias that redirects into it (/interval-timer-switch 404).
- Categories: wall switch sensors, ceiling/wide-view/fixture-mount sensors, photocells, wall stations/dimmers, power packs, digital (SWD)
  and wireless (SWX-...-B) load controllers, UL924 emergency controls. Models: 109 from /support/datasheets/ (108 tied to a product page).
- Fields on 56 products: description 56, image 56, spec 56, install 49, sell sheet/brochure 10, IES 0 (controls, none published),
  certificate 0 (Code Compliance text only). Outcomes: found 56.
- Document types: datasheet, installation instructions (EN/ES), brochures, product selection guides, sell sheets, energy-code guides (IECC,
  ASHRAE, FBC, NYCECC, WSEC), wiring diagrams; all hosted as Google Drive files.
- REF: none (no by-host file); gaps filled n/a vs 30 catalog gap rows (miss_spec 30, miss_install 30: spec on 56/56 pages, install 49/56).
- Blocks 0. dupcheck GATE PASS.
- Top gaps: 1) docs are Drive viewer links, not direct PDFs; 2) 7 products publish no install guide (EPC-A-2, EPC-2, key switch, outdoor photocell,
  UL924 relay SWX-ESRN, ATS, phase dimmer pack); 3) no per-model part list beyond the datasheets page.
