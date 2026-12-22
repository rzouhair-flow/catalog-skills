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
- Stages: 01-05 pass (see each check.md); 06 pass: 247/247 product pages 200 (lead p3 lines 0-85 + 235-246, split-1 p1 86-160,
  split-5 p5 161-234), fetch-based __NEXT_DATA__ capture, 2-2.5 s gap, tabs 2-6; 1 timeout (line 83) retried clean; 0 blocks.
- Discovery: WP sitemap (17 info pages) -> LEX CMS sitemap 247 products = /lex-cms/products/all "Refine 247 Products".
- Outcomes: found 247 (no REF rows: all new). Fields: sku/name/description/image/spec 247, install 223, catalog (sell sheet/brochure) 89,
  IES 54, cert 0 (not published: badge logos only).
- Document types (per-product download entries): Photometry 1,425 (IES + LM-79 + test summaries), Install Guides 329, Specsheets 289,
  Colors & Finishes 247, Sell Sheets 98, Brochures 8, Options & Accessories 3. Doc URLs on www.lighting.exchange/downloads/m-471/.
- Categories: 31 from sub_name ("1045 - LED Floodlight"); 130 pages have no " - " suffix (category other).
- Dupcheck: 247 URL keys, 0 repeated, 0 shared; GATE PASS. Variant pages 0.
- Top gaps: (1) 24 products without install guide (mostly RIS/accessory parts); (2) category missing on 130 pages
  (attributes could supply it); (3) no certificate documents on the site.
