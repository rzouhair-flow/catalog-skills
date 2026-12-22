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

## lighting run (TBD lead fixed proxy + split-2 fixed proxy, 2026-12-13)
- Host: www.lumascape.com (Hunter Industries family), tbd-sites.csv row 94. Bot tier guarded (Cloudflare managed challenge on curl; proxied browser passes; then same-origin fetch()).
- Stage checks: 01-05 pass (see each output/check.md); 06 pass (250/250 captured, dupcheck GATE PASS).
- Discovery: sitemap/product/1-3.xml = 250 unique product pages; /products listing 91 luminaires (all in sitemap); discontinued page 36 slugs
  (12 in sitemap, 18 old slugs redirect to sitemap pages, 6 redirect to /products = removed). Sitemap vs listing: listing is a subset; accessories only in sitemap.
- Capture: lead p1 lines 0-124 (5 batches), split-2 p2 lines 125-249 (5 batches); fetch at 2 s per browser, tabs 2 -> 6; 0 blocks, 0 soft404. Time about 10 min of capture (07:58-08:06 UTC).
- Products 250 (luminaires 91, accessories 159), all new (no catalog REF rows); models 174 (configurator ordering-code groups); outcomes found 250.
- Fields (of 250): sku 250, name 250, description 250, image 235, spec sheet 130, install guide 130, IES 88, catalog/flyer 39, CAD 113, specs 144, cert files 0.
- Luminaires (of 91): spec 89, install 88, IES 88, image 90 (gaps: custom-color and lumago are option/system pages, not fixtures).
- Categories: luminaires by type (in-ground 7, linear 6, underwater 4, downlight 3, surface 3, other 68); accessories: optical 41, mounting/kits 25, control/data 17,
  power supplies 11, drivers 11, cables 7, junction boxes 7, transformers 6, other 34.
- Document types on pages: Data Sheet (spec), Install Guide, IES zip, DXF/BIM zip, Product Flyer (catalog); compliance marks (ETL, CE, RCM, CCC, UL) are icons only.
- Top 3 gaps: (1) certificate files not published (marks only); (2) 120 accessories publish no data sheet (most publish only an install guide or nothing);
  (3) 15 accessory/driver pages carry no product image. Ask Lumascape/Hunter for a product feed (code, data sheet, install, IES) to confirm.
- Outputs: 06_run/output/lighting-results.csv, products.csv, models.csv, lighting-summary.json; merge script lighting-capture/build-results.py.
