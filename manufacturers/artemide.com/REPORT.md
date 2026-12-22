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
- Stage checks: 01 pass (bot tier open) · 02 pass 359 urls (5 listings + Load more + subfamilyChoice expansion; no sitemap) · 03 pass (fetch = DOM) · 04 pass (learned.txt) · 05 pass (11/12, 1 timeout re-captured) · 06 pass 359/359.
- Outcomes: found 359, page_only 0, unavailable 0, not_found 0. All new (no catalog rows; gaps filled 0).
- Fields: sku 359 (9,523 article codes in models.csv), name 359, description 356, image 359, spec sheet 359 (data sheet link, robots-closed), install 336, catalog 124, IES 286, certificate 0.
- Categories (modal Installation): see products.csv `category`. Document types: data sheet PDF per article (robots-closed), Instructions, IES Europe/USA, LDT, DiaLux ULD, 2D/3D/BIM, family brochure.
- Sitemap vs listing: no sitemap (500); listings + family expansion are the only source.
- Time: 10:20-11:17 UTC (57 min, discovery included). Blocks 0. Timeouts 2 (re-captured).
- Top 3 gaps: (1) install/IES only for the first article per product (other articles: feed request); (2) 23 products without an Instructions file in the first-article modal (some modals list only a silhouette); (3) certificate documents not published.
