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

## lighting run (fixed proxy) — done 2026-12-13 10:05 UTC
- Site: osCommerce shop at /blp/, 270 products in 87 category pages, no robots/sitemap, bot tier open.
- **Per-IP cap (not a block):** the site's visitor tracker (osCommerce supertracker) keeps a list of products viewed per visitor IP
  (`products_viewed`, about 255 chars). After about 78 product pages per IP (p5 79, p3 78) within an hour, every product_info.php page returns 200 with a
  SQL error body (`1406 - Data too long for column 'products_viewed'`, 754 bytes) instead of the product. New cookies do not help (keyed by IP).
  It clears after about 60 min with no requests from that IP. Pace for this host: at most 70 product pages per proxy per window, then 60 min idle.
  capture.js stops a batch at the first such page (TRACKER CAP) and leaves those lines st 0 so `drain.sh todo` redoes them.
- Capture: p5 lines 0-140 (7 batches; 79-98 re-captured after the 60 min pause), split-3 p3 lines 141-269 (5 batches; 219-230 re-captured). 270/270, 0 blocks.
- Stage checks: 01-05 pass, 06 pass 270/270; dupcheck GATE PASS (270 url keys, 0 repeated, 0 shared).
- Products by top category: from breadcrumbs in products.csv (GENERAL LIGHTING, LIFE SAFETY-EXIT & EMERGENCY, HORT/CANNABIS LIGHTING, QUICK SHIP).
- Models: 267 model rows, 258 unique (models.csv, from the Model row; lists like "A - B" split). 9 pages share a sku with another page (variant pages kept).
- Fields (270 products, all new): name 270, image 270, sku 263, description 166 (div.description or meta bullets), spec sheet 0, install 0, IES 0, catalog 0, cert 0.
- Login-gated labels (no public links): PRODUCT SPEC SHEET 269, INSTALLATION INSTRUCTIONS 111 (+ accessory 40), IES FILE(S) 123+, HIGH RES IMAGE 231.
- Outcomes: found 270 (sku/name/image/description new), page_only 0, unavailable 0, not_found 0.
- Sitemap vs listing: no sitemap; 87 category pages = the only listing source.
- Top 3 gaps: 1) spec sheets/install/IES need a dealer login or a maker feed (ask Best Lighting); 2) per-IP tracker cap ~78 pages/hour; 3) 104 pages have no real description text.
- Documents (spec sheet, install instructions, IES, hi-res images) are login-gated on every page: labels only.
