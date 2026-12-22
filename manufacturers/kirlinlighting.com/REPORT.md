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
- Stages: 01-05 pass (lead p4), 06 pass. Host kirlinlighting.com (WordPress / WP Engine / Cloudflare, tier guarded, robots open).
- Discovery: product-sitemap 304 = /products/ listing "304 Products". Retired: 1348 models with spec PDFs from the single
  /retired-products/ listing (retired-sitemap URLs all redirect to it) -> models.csv, no page loads.
- Capture: same-origin fetch, gap 2 s, tabs 2 -> 6. Lead lines 0-151 and 228-303 (hand-off), split-5 (p5) 152-241;
  14 lines (228-241) loaded by both (hand-off overlap), merged one line per URL key. 0 blocks, 0 errors.
- Outcomes: found 304/304. Fields: sku/name/description/image 304, spec sheet 303 (LKN-07101 has none), install 280, IES 250,
  catalog 0 and certificate 0 = not published on product pages (Listings/Codes text kept in specs; family brochures on
  25 /literature/ pages, not attached).
- Categories (spec "Type"): Downlight 139, Cylinder 34, Wall Wash 21, Adjustable 19, Nightlight 17, other 74.
- Documents by type: spec sheet PDF, IES zip, Revit zip, installation PDF (shared install guides, e.g. 760277-RECESSED-LUMINAIRE).
- Top gaps: 1) certificates not published as documents; 2) 24 products without install guide (MRI -2 pages, accessories);
  3) family literature pages not mapped to products.
- Feed: ask Kirlin for a product export (sku, spec, install, IES) to skip future crawls.
