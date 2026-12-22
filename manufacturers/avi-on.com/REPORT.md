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
- Stages: 01 pass (bot tier open), 02 pass (63 product pages from page-sitemap; listing adds 0 pages + 9 legacy data-sheet-only products), 03 pass, 04 pass, 05 pass (12/12; etim not published), 06 pass.
- Products by category: network-accessories 15, sensors 11, wall-stations 8, fixture-controls 7, zone-controls 5, touch-screens 4, hardware-accessories 4, power-supplies 2, ul-924 2, other/legacy 5. Models: 145 part rows (128 unique).
- Outcomes: found 60, page_only 3, not_found 0. Fields: name 63, image 62, description 60, install 59, spec 58, sku 54, wiring diagrams 12.
- Document types: data sheets (/pdf/data-sheets/, 58 on resources page), install guides (/pdf/install-guides/, shared Set-Up and Commercial Installation guides on most pages), wiring diagrams, startup guides, Product-Catalog.pdf. No IES, no certificates, no ETIM.
- Time about 30 min; 66 page fetches (63 + 3 ETIM check); 0 blocks.
- Top gaps: (1) install guides are mostly generic shared PDFs, not product-specific; (2) 9 legacy products have a data sheet but no page; (3) batch 000 names lost spaces at <br>.
