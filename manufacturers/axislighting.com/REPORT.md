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

## lighting run (fixed proxy), lead stages 01-05 (2026-12-13)
- 01 pass (bot tier guarded: Cloudflare + CloudFront, no challenge), 02 pass 263 urls (262 sitemap + 1 family listing; 54 family pages), 03 pass (survey 30 cached), 04 pass, 05 pass flagged sku series (12/12 values ok).
- capture: rendered loads (IES list is JS-built, G1), images/fonts/video aborted, gap 3.5 s, tabs 2 up to 6. Pages are slow (15-86 s each). 10 rendered so far (res-002, res-003), 0 blocks; 42 fetched for 03-05 (survey-fetch-*.json) get one rendered load for IES.
- READY FOR SPLITS 263 (todo 253 lines: `sh manufacturers/axislighting.com/06_run/output/lighting-capture/drain.sh todo`).

## lighting (merge, fixed proxy lead + split-1 p1 + split-2 p2, 2026-12-13)
- Stages: 01 pass, 02 pass 263 urls, 03 pass, 04 pass, 05 pass flagged sku series, 06 pass (replay on cache, 0 live requests). dupcheck: GATE PASS (263 url keys, repeated 0, shared 0).
- Products 263 (new 263, gap rows 0, gaps filled 0): found 262, not_found 1 (mri-flexible-ambient-1x1: linked from the Flexible Ambient family page, 404).
- Fields: sku 262, name 262, description 262, image 262, spec sheet 262, install 252, catalog/brochure 207, specs 230, BIM 225, IES 78 products (1,647 .ies links), certificate 0 (not published per product).
- Products by family: 54 families (02_discover/output/family-map.csv); 6 accessories in no family. Models: 263 rows (series sku per product; orderable codes only in spec sheet ordering grids).
- Sitemap vs listing: 262 sitemap products, 257 family links, 1 added from listing (the 404 above), 6 sitemap-only.
- Document types (cdn2 /Documentation/): Spec-Sheets, Installation-Sheets (+ MOUNT.GUIDE under Related-Documents), Brochures, IES-Files (JS-built list), BIM-Files (Revit zip), Control-Specification, Videos, Acoustical-References.
- Browser: 270 records, 261 rendered pages 200, 8 goto timeouts (90 s; retried), 0 blocks. 3 browsers (p5, p1, p2), tabs 1-4, gap 2.5-3.5 s (D15, pages load in 15-100 s).
- Top 3 gaps: (1) IES list possibly incomplete on 19 pages where it never finished loading (wait timeout) + extend-4-surface (rendered load timed out twice; other fields from the 03 fetch); (2) certificate not published (ask Axis for a product export, scope.md feed line); (3) G1/G2 in skill-gaps.md (survey misses JS-built IES and span specs).
