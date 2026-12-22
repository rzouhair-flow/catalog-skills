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

## lighting run (fixed proxy) - lead, 2026-12-13
- 01 pass (tier open, IIS, no robots/sitemap.xml) · 02 pass 124 URLs · 03 pass · 04 pass (capture.js routing) · 05 pass 12/12.
- Check-12 (lines 0-11, res-000.json): sku/name/desc/image/specs/spec 12/12, install 11/12, IES 11/12, catalog 0/12, cert 0/12 (not published).
- Split ranges: lines 12-123 (112 URLs) over 5 browsers; merge = build-results.py; gate dupcheck PASS at 12 keys.
- 06 capture (lead alone, RAM full, 06:28-06:34 UTC, about 6 min): 124/124 x 200, 0 blocks. found 124. Fields: sku/name/image/spec 124,
  description 119, install 100, IES 51, catalog 4, cert 0. Variant pages 6 (3 series listed in 2 lines). dupcheck GATE PASS.
- Categories (breadcrumb): Spec Grade Architectural, Spec Grade Commercial, Spec Grade Industrial, Remote Fixtures, Distributor Select,
  Emergency Drivers / Fluorescent Emergency Ballasts, Central and Inverter Systems, Accessories and General Information.
- Document types: Catalog Sheet (spec), Instruction Sheet (install), Photometric Data (htm page of IES/iso zips), Revit Files (zip), Brochure (4).
- Top gaps: 1) cert not published per product (site-wide ISO 9001 only); 2) models live only in catalog-sheet PDFs (pdf_parse later);
  3) 24 pages without instruction sheet (accessories, central systems, drivers).
