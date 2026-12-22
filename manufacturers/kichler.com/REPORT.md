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
- Stages: 01-05 pass (bot tier open, Vercel; 5,734-line list from sitemap; check-12 12/12), 06 pass (see 06_run/output/check.md).
- Products: 5,298 product pages (one per finish SKU), 976 product/collection groups (models.csv), 6 variant pages sharing a SKU (kept).
  Categories: see lighting-summary.json `categories`. 151 sitemap URLs are dead (404 page + JSON) -> unavailable.
- REF: no by-host REF; catalog gap rows 5,203 (miss_install 5,166, miss_spec 5,197) -> gaps filled n/a by row; per field: install 4,214, spec 5,298.
- Sitemap vs listing: shelf pages list through Algolia client-side; sibling finish URLs (product.urls) on every product: 0 not in the sitemap.
- Document types (docsWarranty categorization): Instruction Sheet 5,007, Data Sheet 728 (certificates of conformity + compatibility sheets),
  Photometric 359 (IES zips), Marketing 86 (sell sheets), Catalog 1, unlabelled file names (compatibility matrices, is-*.pdf instruction sheets).
- Time: about 3 h 45 min wall (13:47-17:47 UTC), 2 browsers. Blocks: 0.
- Top gaps: 1) install guide not published on 1,084 pages (mostly accessories, stems, chains, tape parts); 2) spec sheet only as generated
  /api/spec-sheets link (robots Disallow, not fetched); 3) certificates only on 75 pages, ETIM not published.
