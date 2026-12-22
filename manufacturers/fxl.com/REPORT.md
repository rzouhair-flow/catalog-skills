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

## lighting run (fixed proxy, lead; split-4 on fixed proxy) 2026-12-13
- Stages: 01-05 pass (see check.md); 06 pass. Bot tier guarded (Akamai: curl 403, browser fetch 200), 2 s gap, tabs 2 -> 6, 0 blocks.
- Discovery: sitemap index (3 pages, 5930 URLs) -> 140 EN /product/ pages; /products listing 129 links (10 aliases redirect into
  sitemap URLs, 1 404); 8 accessory listings + Luxor = 200 nodes; 51 more accessory nodes linked only from product pages (list b).
  3049 sitemap /node/ URLs sampled 31 = photo nodes, skipped.
- Results: 387 URL keys; 385 products = 140 product pages (product-type series + 5 SKU PIM pages) + 245 accessory SKUs; 2 photo nodes not_found.
  Outcomes: found 380, page_only 5, unavailable 0, not_found 2. Variant pages (same sku, several URLs): 38 (e.g. TN-60, TG-61, CA, DM).
- Fields (385): sku 385, name 385, description 311, image 380, spec 136, install 125, catalog 129, IES 76, cert 0.
  Product pages (140): spec 136, install 125, catalog 129, IES 76, image 140, description 138.
- Document types (docs table data-category): spec 238/40/41/167 (autogen /print/pdf/node/N spec sheet), install 165/43,
  marketing 176/166/8596/4881/183, photometrics 180 (IES zip), replacement parts 6841, software 876/261.
- Not published: certificate documents (UL/CE are configuration options); documents on accessory pages.
- Top gaps: 1) IES on 64 product pages absent; 2) accessory descriptions empty on 74 nodes (short name only); 3) install guide missing on 15 product pages (lamps, controls).
- Page loads 399 for 391 URLs: 8 double loads (318-325) from the hand-off arriving after split-4's batch started.
