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

## lighting run (fixed proxy, 2026-12-13, TBD lead)
- Brand Ecosense -> www.ecosenselighting.com (Korrus); same host carries Korrus lines Lumium and Soraa (kept, brand per line in products.csv evidence).
- Stages: 01 pass (bot tier open), 02 pass 149 urls (sitemap 149 product pages; /product-search/ listing 144 = subset, sitemap adds 5 OIO pages), 03 pass (server HTML, fetch = loaded), 04 pass (routes in learned.txt), 05 pass (30 pages), 06 pass 149/149.
- Products by category: TROV linear 15, TROV accessories 39, RISE floodlights 8, RISE accessories 22, OIO 5, EcoSpec accessory 1, Lumium 35, Soraa lamps 22, Soraa accessories 2.
- Models: 153 Soraa ordering codes (LM79 report names). Other lines state codes only in spec sheet PDFs (not opened).
- Fields filled (all new, no REF): name 149, description 149, image 146, spec sheet 147, install 98, IES 80, catalog 82, cert 0.
- Document types (folder names): spec-sheets (+ photometry spec sheets), installation-guides, ies-files, LM79 test reports, EU energy labels, cad-drawings/revit/3d-pdf, compatibility charts, marketing (catalog, brochures, 101 guides). /resources/ indexes 860 doc links; /products/discontinued/ 64 docs without product pages.
- Outcomes: found 147, page_only 2 (OIO Bar, OIO Line "Coming soon"). Blocks 0. Time: about 15 min (01-06), capture about 8 min.
- Top gaps: 1) no SKUs on pages (ask for a feed); 2) certificates not published; 3) install guide absent on 51 pages (Lumium luminaires, Soraa lamps, some accessories).
