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
- Stage checks: 01 pass (bot tier open; slow server), 02 pass (280 pages: 264 cnj_catalog + 16 series), 03 pass, 04 pass,
  05 pass (12/12), 06 pass (280/280, 0 blocks). Time: 16:30-16:56 UTC, about 26 min (capture 12 min).
- Products by kind: 263 catalog items, 16 series pages, 1 post (Magneto Bulb). Category not stated per item (breadcrumb = Catalog Items);
  55 /catalog/<category>/ listing pages exist but were not loaded.
- Sitemap vs listing: cnj_catalog-sitemap (264) is the catalog; /catalog/ taxonomy and /product-filter/ list the same posts;
  WooCommerce holds only the ORBS 3D configurator.
- Document types: spec sheets (spec-*.pdf) 265 pages; install guides (INSTALL-*.pdf + canto videos) 168; IES 3754 links / 240 pages;
  brochures 24; CAD/Revit zips (kept out of fields); certificates none.
- Outcomes: found 265, page_only 15 (Magneto accessories, Rush Series page with no docs). Per-field filled vs catalog: n/a (no REF).
- Blocks: 0.
- Top gaps: (1) no SKU on site (name used; models from IES file names); (2) install guide on 168/280 only (catalog gap 182);
  (3) no description on 21 Magneto (Mag-) pages; category needs the /catalog/ listings.
