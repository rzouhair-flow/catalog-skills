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
- Stages 01-05 pass; 06 pass (see 06_run/output/check.md). Host www.rollandhill.com (Shopify), bot tier open, fetch-based capture, 2 s gap, tabs 2->6.
- Discovery: products sitemap 569 = products.json 580 minus 11 `-imperfect` outlet handles; 39 non-catalog dropped (36 finish Samples, 2 tees, order-fee) -> 530.
- Capture: lead p5 lines 0-269 (+ check 405-410), split-2 p2 270-529; 530/530 200, 0 blocks, ~25 min.
- Outcomes: found 530. Fields: sku 524 (variant SKUs, 3,130 variants / 3,096 unique), name 530, description 506, image 530,
  spec sheet 471, install guide 362, IES 0, catalog 0, certificate 0 (not published on product pages).
- Categories (Shopify product_type): Pendant 127, Sconce 113, Chandelier 66, Mirror 29, Table Lamp 25, Candle Holder 25, furniture ~50, other.
- Variant pages: 121 `-in-stock` quick-ship pages (own URL key, SKU suffix -IN-STOCK); 34 variant SKUs on 2+ URLs; not merged (Update 2 rule 5).
- Documents: Spec_*.pdf (spec sheet), Install_*.pdf (installation instructions) on cdn/shop/files; no other document types.
- Top gaps: 1) IES/photometry not published; 2) install guide missing on 168 pages (furniture, candle holders, bulbs, new 2025 lamps); 3) no spec sheet on 59 (bulbs, glass, custom pieces, showroom pieces).
