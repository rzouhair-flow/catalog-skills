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
- Stages: 01 pass (bot tier open) · 02 pass 1498 urls (site GraphQL; sitemap 0 products) · 03 pass (PDP = GraphQL getProductDetailForProductPage)
  · 04 pass (capture.js routing) · 05 pass 12/12 · 06 captured 1498/1498 (lead 0-749 in res-000..004, split-1 fixed proxy 750-1497 in res-101..104).
- Method: no page loads; the page's own GraphQL, 20 products per POST, 75 requests total, gap 2 s, tabs 2 up to 5. Blocks 0.
- Products 1498 (all new, no REF rows): 1155 current (incl. replacement glass/parts), 326 outlet/retired, 17 custom gallery. Models 31,064
  (configurable variants with smart string + grouped items). Variant pages 0.
- Outcomes: found 1498. Fields: sku/name/description/image 1498, install 1343, custom drawings (catalog) 1017, CAD 2D/3D 1012,
  spec 0 (generated tearsheet, no URL), IES 0 and certificate files 0 (not published).
- Categories: from GraphQL category paths (products/view-by-category/..., outlet/..., custom-products-gallery) in products.csv.
- Documents: install sheets + CAD + custom drawings on the Pimcore asset CDN d2seu9lxno5qgj.cloudfront.net/assets/.
- Top gaps: 1) spec sheet only as an in-page tearsheet (ask for feed) 2) 155 products without install sheet (mostly replacement
  glass, stem kits, chains) 3) UL listing text not captured (select attributes, fixed in capture.js).
- dupcheck.py hubbardtonforge.com: GATE PASS (1498 url keys, repeated 0, shared 0).
