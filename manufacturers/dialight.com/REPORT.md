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
- Stages: 01-05 pass (see each check.md); 06 pass: 449/449 list lines, GATE PASS (dupcheck 0 repeats, 0 shared).
- Site: WordPress (nginx + page cache), bot tier open. 59 sitemap pages = 48 family + 11 category pages (listings add 0).
  Part numbers come from admin-ajax `em_process_table_ajax_request` (12/page). The AJAX list is per product GROUP, not per family:
  13 groups, 5,478 rows stated, one representative post each. Part pages `/part/<PN>/` were skipped (rule 3.11): they repeat the family docs.
- Products by category (family pages): area 6, high-bay 6, linear 12, wallpacks/bulkheads 9, obstruction 5, floodlights 6, street 2, emergency/exit 2.
- Models: 6,048 part rows -> 5,469 unique SKUs (models.csv). Family by description 5,314; by part-URL family 155 (obstruction kits, signals: no brand word).
- No by-host REF (catalog 1,314 gap rows, no dump): 5,943 result lines, all `found` (new). Filled per field: sku 5,895, desc 5,943, image 5,943,
  spec 5,929, install 5,694, IES 5,594, catalog 5,248, cert 5,481.
- Document types (accordion labels, 48 families): Spec & Data Sheets 134, Installation Manuals 211, IES Files 225, LM-79 Reports 287,
  Certifications 166, Brochures (& Catalogs) 81, 2D Drawings 371, 3D Drawings 398, Revit 81, Warranties 3, Case Studies 4.
- Blocks 0. Time: about 25 min of capture (556 fetches at 2 s, 2-6 tabs).
- Top gaps: (1) install manual not published for 7 families (IECEx linear, CE emergency wallpack/bulkhead, Vigilant GRP, DuroSite NSF,
  DuroSite HO flood, SafeSite flood); (2) docs are family-level, so a part inherits every regional sheet (UL/CE/APAC); (3) the server table
  shows a filtered subset (e.g. 758 vs 1,367): the family-to-part link comes from the description, not from the site.
DONE dialight.com: 5943 products (new 5943, gaps filled 5943), 0 blocks
