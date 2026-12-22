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

## lighting run (fixed proxy, lead; splits p1-p4), 2026-12-13
- Stages: 01 pass (guarded: Cloudflare, no challenge), 02 pass (no product sitemap; 22 categories -> 403 ranges -> 23 accessory
  sub-ranges = 4934 pages), 03-05 pass (check-12 12/12), 06 pass (4934/4934 lines, 5 browsers, 0 blocks).
- Products 4914 (all new, gaps filled 0; no catalog REF), models 4914 (one SKU per page; line = range); 20 listing pages dropped.
- Outcomes: found 4914, page_only 0, unavailable 0, not_found 0.
- Fields: sku/name/image/description 4914, spec sheet 4866, install 2188, IES 2802, certificate (CE document) 3596, catalog 0.
- Top categories: Discontinued 865, Pendant 567, Recessed ceiling 446, Surface ceiling 399, Outdoor accessories 368 (25 categories).
- Sitemap vs listings: sitemaps hold only posts/pages (no products); every product came from listings. 332 project pages excluded.
- Document types per product: product + family spec sheet, installation manual, technical drawing, 2D CAD, BIM IFC, DIALux ULD, IES zip, CE document.
- Time: about 2 h 40 min (discovery 1 h 20 min, capture 1 h 20 min). Server slow (5-120 s/page); 11 timeouts retried OK.
- Top gaps: 1) install guide missing on 2726 pages (accessories, poles, many indoor: not published); 2) no prose description
  (meta description = spec summary); 3) no per-product catalog (only /catalogues/ PDFs).
- dupcheck ligman.com: GATE PASS.
