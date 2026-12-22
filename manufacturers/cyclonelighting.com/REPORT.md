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
- Stages: 01 pass (bot tier open), 02 pass (sitemap 26 URLs; all-luminaires 76 product pages + poles + mounting arms = 78), 03 pass, 04 pass, 05 pass (12/12), 06 pass.
- Products by category (Mounting Type on page): Post Top 33, Pendant 18, Side Mount 15, Bollard 8, Poles and brackets 2, Catenary 1, Wall Mount 1; largest families: Elencia 8, Bollards 6, Domia 4, Marina 4.
- Models: 76 (h1 code; grouped codes such as AG10T4A-B-C-D = one page for the lettered variants). REF: none (full-site); catalog 98 gap rows.
- Outcomes: found 78. Fields: sku 76, name 78, desc 78, image 76, specs 76, spec 78, install 5, catalog 72, IES 76, cert 0.
- Sitemap vs listing: sitemap lists 3 of 76 product pages; listings are the catalog. Category listings union 67, all inside all-luminaires.
- Document types: spec sheet (+Amber, FR variants), brochure, IES zip, photometric data PDF, Revit zip, tenon reducer sheet (generic, not attributed), install instructions (5 pages).
- Blocks 0. Time about 8 min (16:50-16:58 UTC).
- Top gaps: 1) install guides not published on 73/78 pages (catalog miss_install 95 stays open: ask Cyclone/Acuity for install sheets);
  2) no certificate documents per product; 3) poles/brackets have no per-SKU pages.
DONE cyclonelighting.com: 78 products (new 78, gaps filled n/a: no by-host REF vs 98 catalog gap rows), 0 blocks
