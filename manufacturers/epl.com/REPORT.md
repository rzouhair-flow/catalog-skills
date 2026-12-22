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
- Stage checks: 01-06 pass (`uv run python _tools/gate.py --status manufacturers/epl.com`). 07-09 not run (lighting scope).
- Host epl.com (Edison Price Lighting), WordPress/Avada + WooCommerce on WP Engine; bot tier open; 0 blocks.
- Discovery: product-sitemap 565 /product/ pages = catalog 565 gap rows; product_cat/tag/characteristics sitemaps are facet pages; 93 family/landing pages scanned for docs.
- Products by line (h1 prefix): BOLD downlights/cylinders, EPD/EPS downlights, EAC/EPC cylinders, Artima A2/A3/A5, MM/MX/MW/LX2/MAX/ART track heads, ESS Essence track, FR/sample Free Series, UPY/UNICEP/SL*/AUTOBUS track systems, FINO linear, accessories.
- Outcomes: 565 lines: found 545, page_only 20, not_found 0, unavailable 0.
- Per field: sku 562, description 562, image 530, spec sheet 387, IES 163, brochure 146, install 1, certificate 0.
- Document types: spec sheet (media/AlfSpec, media/spec, media/sheet), IES zip (media/ies, /ies-files/ 460), Revit zip, brochure (/brochures/ 27), installation (media/installation: 1 linked).
- Time: about 70 min capture (15:54-17:03 UTC) + 5 min family scan. Blocks 0; timeouts 5 (retried OK).
- Top 3 gaps: (1) install guides not published (1/565): ask Edison Price for an install-instruction feed; (2) spec sheet missing on 178 pages
  (UPY/UNICEP/SL track parts, EAC cylinders, ESS-3xx heads, MX/STR/SPR): not on product or family pages; (3) 35 pages show only the Woo placeholder image.
