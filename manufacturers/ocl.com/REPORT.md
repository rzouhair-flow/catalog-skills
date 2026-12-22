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

## lighting run (fixed proxy), TBD OCL -> ocl.com, 2026-12-13
- 01-05 pass; bot tier open; 111 product pages (sitemap == listings); check-12 captured (res-000.json, 0 blocks).
- READY FOR SPLITS 111 (lines 12-110 open, 99 pages), 5 browsers, tabs 2 -> 6, gap 2 s.
- p1 range 12-31 done (res-001.json, 20/20, 3 tabs, 2 s, 0 blocks)
- p1 hand-off 82-91 + 101-110 done (res-b002/b003.json, 20/20, 5 tabs, 2 s, 0 blocks)

## lighting (merge, fixed proxy, 2026-12-13)
- Stage checks: 01-05 pass; 06 pass 111/111; dupcheck.py ocl.com GATE PASS (111 url keys, repeated 0, shared 0).
- Products 111, all new (catalog gap rows 0 -> gaps filled 0); outcome found 111. Models 79 (spec PDF codes).
- By category (listing membership, overlaps): pendant 59, sconce 24, ceiling 16, outdoor 12, acoustic 10, shapes & clusters 10, printz 6.
- Per field: name 111, description 111 (Features list), image 111, spec sheet 111, sku 102, DWG 107, photometrics/IES 106,
  install guide 86, catalog/sell sheet 37, Declare label 16.
- Variant pages: 42 pages share 19 SKUs (one spec sheet per family, e.g. CT1 ceiling/outdoor/sconce); kept per Update 2.
- Sitemap vs listing: product-sitemap 111 == 7 category listings + /product/ archive 111, 0 differences.
- Document types: product page Downloads = spec sheet, install (PDF/zip), DWG/Revit, photometrics zip, sell sheet,
  Declare label; /resources/ = brochures, posters, presentations, sell sheets; /declare/ = Declare product matrix.
- Capture: 132 records over 10 res files (lead 53: 0-31, 82-91, 101-110, 80; split-2..5 the rest); 20 pages loaded twice
  (hand-off 82-91 / 101-110 overlapped split-4 / split-5 batches built before the hand-off); 1 fetch abort (line 80,
  split-4) re-captured by the lead. Blocks 0. Time about 12 min (05:14-05:27 UTC).
- Top gaps: install guide not listed on 25 pages (Rev, Camelot, Regency, Una outdoor...); sku blank on 9 pages
  (shapes / signature clusters / glowball-glowstick sheets name no code); Declare labels on 16 pages only (matrix on /declare/).
DONE ocl.com: 111 products (new 111, gaps filled 0), 0 blocks
