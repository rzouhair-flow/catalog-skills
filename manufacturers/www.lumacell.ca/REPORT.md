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

## lighting run (fixed proxy, 2026-12-13)
- Stages: 01-05 pass (see each check.md); 06 pass 115/115 (lead alone on fixed proxy, coordinator split: p5 took www.ready-lite.ca; batches 000-004, tabs 2 -> 3 -> 5 -> 6, fetch, 2 s gap, tier open; 115 x 200, 0 soft 404, 0 blocks; sku 115, name 115, description 115, image 115, spec 115, install 88, catalog 19, IES 49, cert 0 (not published as documents), ETIM 0 (not published); discontinued 6; dupcheck GATE PASS)
- Products by category: Battery units 29, Pictogram signs 28, Remote fixtures 21, Exit and bilingual signs 17, Inverters and central battery systems 6, Sortie signs 6, Options and accessories 5, Monitoring systems 3.
- Models: pages state series only (ordering codes in the Technical information PDFs); models.csv header only.
- REF outcomes: no REF file (TBD brand, catalog gap rows not keyed to this host); all 115 products new, outcome found 115.
- Sitemap vs listing: product-sitemap.xml EN = all-products listing = 115; 0 differences. FR /fr/produit/ pages excluded (translations).
- Document types: Specifications (Technical information, search.abb.com), Instructions (instruction sheets), Flyers (flyers / range brochures),
  Photometry (photometric .htm pages + IES downloads), Videos (YouTube), Other (Revit zips; Ready-Lite also files Ultima+ IES here).
- Blocks: 0. Top gaps: install guide missing on 27 pages (accessories, inverters, monitoring); no certificate documents
  (approvals = logos: CSA, cUL, NSF); IES on 49/115 only.
