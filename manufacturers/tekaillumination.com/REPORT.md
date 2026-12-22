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

## lighting run (fixed proxy), 2026-12-13

- Stages 01-06 pass (01 bot tier open; 02 sitemap 121 detail URLs -> 89 ids; 05 check 12/12; 06 89/89 pages, 0 blocks). About 25 min.
- Products by category (88): Architectural Surface 19, Mounting Options 15, Transformers 9, Floodlights 9, Pathlights 8, Accessories 8,
  Drivers 7, Bollards 4, Pole & Post Tops 3, Pendants 3, Low Level 3. Models (title codes): 54.
- Sitemap vs listing: home (?all) lists 44 luminaires, all in sitemap; category pages repeat ids under umbrella categories (area, ceiling-mount, stemmed-wall-mount).
- Documents (per product page, Downloads list): Spec Sheet 88, Installation Instructions 88, Catalog Pages (brochure) 85, Photometrics zip (IES) 85, CAD dxf zip 85.
  Certificates: not published. ETIM: not published (3 pages). Site catalog: /images/catalogs/tekageneral.zip.
- Outcomes: found 88, unavailable 1 (stale alias). REF: none (catalog 86 rows, 0 gap rows) -> gaps filled 0, new 88.
- Blocks: 0. Top gaps: (1) no SKU code in 34 titles (Arcade series, accessories, drivers, transformers); (2) no certificates; (3) specs only as SVG images.
