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
- 2026-12-13 11:19-12:12 UTC (~55 min). Lead p4 (01-05, lines 0-1139), split-3 p3 (lines 1140-2263). Fetch mode in own context, 2 s gap, tabs 2->6.
- Stage checks: 01 pass (tier open: Cloudflare CDN, no challenge), 02 pass 2264 urls (product-sitemap 1-3), 03/04/05 pass (12-page check, 12/12), 06 pass 2264/2264.
- Products by category: 2264 /product/ pages (WooCommerce grouped products), 28,509 SKUs from their SKU tables (models.csv); 0 SKUs on 2+ pages.
- Outcomes: found 2262, page_only 2 (/product/terminator/, /product/volta-4-5-tunable-white-20/: empty pages, no SKU table), unavailable 0, not_found 0.
- Fields filled (pages): sku 2262, name 2264, description 2261, image 2261, spec sheet 2262, install guide 1857, IES 1409, catalog 0, certificate 0.
- Document types: spec sheet (/specsheet_pdf/ PDF or page-generated ?download=specsN), install instructions (/inst_sheet/), IES zip (/ies_files/), dimming report (/dim_report/). No brochures or certificate documents on product pages; cert = badge images (ul_logo, etl, title24, damp, wet) in products.csv evidence.
- Sitemap vs listing: 216 product-category listing pages not opened (rule 3.11; product pages carry every field).
- Blocks: 0. One slow spell (batch 004, 6 fetch timeouts, no block page) -> 2.5 s / 4 tabs for 31 clean pages, then back to 2 s.
- gaps_filled per catalog row not computed (no by-host REF); catalog gaps in domain-queue.csv row 60: miss_descr 23,617, miss_spec 23,617, miss_install 4, miss_image 406.
- Top gaps: (1) certificates not published as documents; (2) 407 pages state no install sheet; (3) no REF to map catalog rows -> pages (join on models.csv SKU).
- dupcheck.py waclighting.com: GATE PASS (2264 url keys, repeated 0, shared 0).
