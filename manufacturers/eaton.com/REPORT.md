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
- Stages 01-05 pass, 06 pass (see 06_run/output/check.md). Time about 30 min (15:20-15:50 UTC 2026-12-13). Blocks 0 (Akamai, guarded tier).
- Products: 211 Crouse-Hinds lighting family pages: lighting-and-controls 65, highbay-lowbay 38, airfield 68, marine interior 14,
  fixture hangers/poles 13, obstruction 12, emergency/exit 11 (counts before 10 redirect merges). Models 0 (SKU lists = Coveo only).
- Outcomes: found 209, unavailable 1, not_found 1 (HTTP 500). Filled: install 165, spec 207, desc 210, image 201, catalog 146, ies 81, cert 80.
- Documents by type (resources JSON groups): Installation instructions (IF sheets), Catalogs, Brochures, Certification reports,
  Declarations of conformity, IES photometric files, 3D models, Product specification guides.
- Sitemap vs listing: listing pages are client-built (0 links in server HTML); sitemap gave all 221 families.
- Top gaps: 1) the 1080 catalog gap rows are likely SKU pages (skuPage.<SKU>.html, with per-SKU IF sheets), not matched without the catalog URLs;
  2) no SKU list (empty skumaps, Coveo Models tab); 3) no catalog access in this session (DATABASE_URL unset).
