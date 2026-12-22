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

## lighting run (fixed proxy, TBD lead, 2026-12-13)
- Brand: Pinnacle Architectural Lighting (parent Legrand) -> https://www.pinnacle-ltg.com (own site; no queued host serves it). Evidence: runs/lighting-gaps-2026-12-13/by-host/TBD-pinnacle-architectural-lighting.md
- Stages: 01 pass (bot tier open) | 02 pass 132 urls | 03 pass (walk-through; survey classifier gap) | 04 pass (capture.js routing) | 05 pass 12/12 | 06 pass 132/132
- Discovery: no sitemap (robots names none, /sitemap.xml 404). Listing /products?page=0..8 = 132 /product/ pages; engine link crawl 103 (all inside); 30 family pages + /products in family-urls.txt; finder = facets only.
- Capture: same-origin fetch() in own contexts, 5 browsers (p5 lead lines 0-54 + 114-131 = 73; p1 55-74; p2 75-94; p3 95-113), gap 2 s, tabs 2-5. 0 blocks, 0 x 404.
  p3 had 17 fetch timeouts at 90 s at 2 s / 2 tabs (no 403/429, no block page): retried at 4 s / 1 tab, 17/17 ok. Next run: treat as guarded (5 s, 1 tab start).
- Products 132, new 132 (catalog gap rows 0: TBD brand), gaps filled 0. Outcomes: found 132.
- Fields: name 132, description 132, image 132, spec sheet 132, install guide 132, IES 128, catalog/brochure 105, sku 125, certificate 0 (not published per product; Declare labels only on /declare).
- Models: models.csv 125 codes (spec PDF stem `<CODE>_LED_SPEC`, else "(CODE)" in the first paragraph). Variant pages same sku: 18 URLs / 9 codes (FINA direct vs recessed share F14D..F48D, LINERO single/dual, VERBENA alt-joint), kept per Update 2.
- No sku (7): fina-acoustic drum/flores x4, nook-surface (spec `NK Spec_2.pdf`), pika-suspended/-wallceiling (`PK_SUSP_SPEC`, `PK_ARM_SPEC`): not guessed; ask-for-feed.
- Document types: spec sheet, installation instructions/booklet, family brochure, product selection guide, IES zip, Revit zip.
- Top gaps: 1) certificates not published per product; 2) 27 pages with no brochure; 3) 7 pages with no printed ordering code.
- Files: 06_run/output/lighting-results.csv, products.csv, models.csv, lighting-summary.json; 02_discover/output/lighting-still-missing.csv. Not committed.
