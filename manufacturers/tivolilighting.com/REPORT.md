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

## lighting run (fixed proxy, lead; split-5 on fixed proxy), 2026-12-13 14:17-15:00 UTC
- Stage checks: 01-06 pass (see each output/check.md). Bot tier open (Flywheel + Fastly), 0 blocks, 0 challenges.
- Discovery: tivoli_product-sitemap 198 + 4 mega-menu URLs (all 4 redirect to sitemap pages) = 198 product pages; 123 category
  listing pages hold 388 product links, 0 not in the sitemap. One sitemap entry (/tivoli-product/resources/) is the Resource Center, not a product.
- Products by category (first listing): surface 20, vast-accessories 13, static-white-color 10, hardware 10, trace-pro 7, linear-rigid 7, ...
- Models: 74 order codes from IES file titles (models.csv). The site publishes no SKU field.
- Document types (#download_sec groups): Specification, Installation, IES File, Sale Sheet, Home Run Chart, Sustainability (DECLARE labels).
- Outcomes (198 lines): found 197, page_only 1. Fields: description 197, image 196, spec 196, install 142, IES 68, sale sheet 37, cert 7.
- catalog gap (domain-queue row 70): 863 gap rows, miss_image 696, miss_install 124, miss_sku 301. No by-host REF, so every line counts as new.
- Top gaps: (1) SKU not published (only IES order codes); (2) install guide missing on 56 pages (accessories, drivers, controllers);
  (3) UL/CSA certificates not published.
- dupcheck: GATE PASS (198 URL keys, 0 repeated, 0 shared).
