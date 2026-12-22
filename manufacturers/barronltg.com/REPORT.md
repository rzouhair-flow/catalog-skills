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

## Run 01-06 (2026-12-11 02:09-03:12, rung 1 plain HTTP; coordinator wrote this from the hand-back)
- 01 pass; 02 pass 319 urls (`sitemap-products.php`); 03 pass flagged: sku series (JSON-LD mpn = series; orderable part numbers in `#skus` tab); 04 pass; 05 pass flagged 12/12; 06 pass 302/303 (16 unpublished ids return the site's own 403: dead-urls.txt; id=80 truncated page).
- 06 coverage /303: sku, name, description, category, image, specs 302; spec_sheet 295; children 279 (7,758 part numbers); installation 204; catalog 152; drawing_cad 113; manual 44.
- sample REF 499 rows: 421 matched; sku 0->421 (400 also with part numbers), spec sheet 410 (25 new, 0 differ), image 421. Growlite (26 rows) 301s to growlite.com: own workspace needed.
- Gaps: G10 engine treats a page's own 403 as a host block (45-min pause); G11 the word "captcha" (reCAPTCHA script in every page head) tripped the block check (fixed in pack after this run); G4/G6/G8 hand routes for image and part numbers.

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 183 (0 in done-urls) -> 183 URL keys. New products: 0 (sitemap-products.php 319 ids = 319 known; sitemap-pages has no other product lists).
- Cache held 0 Barron pages: section A = 06 results + 12-page plain-HTTP check (`05_check_12/output/lighting/`, rung 1, 0 blocks).
- Playbook fix G12: spec_sheet from the 'Spec Sheet' button (12/12 on cache, 0 requests). Listing first: `install-instructions.php` (series == JSON-LD mpn) filled 9 install links.
- Per field, before -> after: install 97 -> 87 (listing 9, page 1); catalog 151 -> 151 (not published: 0/20 live pages, literature.php names none); spec_sheet 8 -> 1 (XEB-WC wire cover has none); sku/description/image 1 -> 0 (id=80, truncated in 06, now full).
- Browser: 0 page loads (browse list empty after stop early, rule 3.11). Live requests 28 (4 sitemaps, 3 listings, 21 product pages), 0 blocks. dupcheck GATE PASS (URL key keeps the detail.php query, G13).
- Files: `06_run/output/lighting-results.csv` (183 lines), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv` (176), `lighting-new-urls.txt` / `lighting-ref-urls.txt` (empty).
- Next: 07 links, 08 verify. Feed ask: brochure/install per series exists only as PDFs; ask Barron for a part-number + document-URL export.
