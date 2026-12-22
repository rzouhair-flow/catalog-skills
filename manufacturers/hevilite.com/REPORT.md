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

## lighting run (fixed proxy) - lead, 01-05
- 01-05 pass (browser only). bot tier open. 454 product URLs (sitemaps; listing 427 + 27 sitemap-only lines).
- fields: sku, name, description, image, spec sheet on 12/12; IES 2/12; install, cert, ETIM not published.
- READY FOR SPLITS 454 (02_discover/output/lighting-ref-urls.txt; capture.js + drain.sh in 06_run/output/lighting-capture/). 0 blocks.

## lighting run (fixed proxy) - capture + merge
- 454/454 product pages captured (p1 0-90, p2-p5 splits), 0 blocks. Server returned intermittent HTTP 500 under 5-browser load (about 1 in 3 at 2 s); gaps raised to 3-15 s, per-URL retries cleared all.
- fields: sku 454, name 454, description 454, image 454, spec sheet 450, IES 73, install sheet 38 (`*-INST-SHEET*.pdf`), certificate 0, ETIM 0 (not published).
- no spec sheet: /bollards/c01730/, /catenary/c02431/, /surfaceentry/c01400-1/, /glareshieldsentry/gl-lp/.
- variant pages (same sku, 2 URLs): HL-928, C01400, HLT-20M, HLT-40M, HLT-60M, HLT-100M (kept, Update 2).
- catalog/brochure: 12 family PDFs on /literature/ only (not linked per product; not assigned).
- outputs: lighting-results.csv, products.csv, models.csv (454), lighting-summary.json; merge: lighting-capture/merge.py. dupcheck GATE PASS.
- top gaps: install sheets sparse (38/454); no certificates; host unreachable without proxy (engine can't replay).
