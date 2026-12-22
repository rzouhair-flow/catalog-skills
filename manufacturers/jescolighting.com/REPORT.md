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

## lighting run (lead fixed proxy, splits p2/p3/p4), 2026-12-13
- Stages: 01-05 pass (lead p5); 06 pass: 829/829 lines captured, 0 blocks, 0 HTTP errors, fetch() in the open host tab,
  gap 2000 ms (2500 ms after slow loads), tabs 2 -> 6. Lead lines 0-317 + 367-414; split-4 318-366 + 415-621;
  split-2 622-741; split-3 742-828 (17 photometric pages).
- Site: WordPress GoodLayers, open tier; sitemap = 811 /portfolio/ pages + 18 /resources/photometric/ pages; the
  /products/, /product-families/, /new-products/ listings add no page outside the sitemap.
- Rows (one per URL key): 810 = 549 product pages (586 model rows, multi-model headings split), 202 family/category pages,
  59 other portfolio pages (charts, comparisons, empty overstock lists). Outcomes: found 809, page_only 1.
- Fields filled (of 810): name 810, image 806, description 604, spec sheet 522, install 305, catalog 409, IES 195
  (157 resolved to the photometric zip/ies files, the rest keep the photometric page section link), certificate 0.
- Top categories: Overstocked 185 (102 products + 83 family pages), Downlights 113, Accessories 118, Flexible Linear 105, Track Lighting 54.
- Documents: spec sheets wp-content/specsheets/, install wp-content/installation/ (+ product_info guides), catalogs =
  3d-flip-book pages or LCAT PDFs, IES = wp-content/photometrics/ zips on the photometric pages. Robots closes *.pdf: links only.
- Not published: certificates (only cUL/ETL badge images). Variant pages (same sku on 2+ URLs): 11.
- Top 3 gaps: (1) install guides on 305/549 product pages only; (2) product-page IES anchors drift from section ids (38
  unresolved, kept as page link); (3) 206 pages with no description beyond the title (mostly family/overstock pages).
- Merge: build-results.py (re-parsed check-12 from cache with final rules). dupcheck jescolighting.com: 810 url keys,
  repeated 0, shared 0, GATE PASS.
