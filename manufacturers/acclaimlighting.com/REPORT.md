# Report: acclaimlighting.com (Acclaim Lighting)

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

## lighting run (fixed proxy, 2026-12-13)
- Stages: 01-05 pass (gate.py --status), 06 pass: 188/188 pages st 200 by same-origin fetch, 0 blocks, 0 challenges.
- Browsers: p5 (lead, lines 0-99, 2 -> 6 tabs, 2 s) + p3 (split-3, lines 100-187, 2 -> 4 -> 3 tabs; 3 timeouts at 151-153, gap 2.5 s, re-fetched OK). About 12 min of capture.
- Products by category (JSON-LD category): see products.csv `category`; 188 product/series pages, 141 in /collections/all + 47 legacy/older-generation pages from the sitemap only.
- Models: 311 variant/configuration codes from JSON-LD (e.g. DAG-2#1-#A#N-WH-1), 310 unique; 1 code (XT2#-2#1-####) on 2 pages (variant pages kept, Update 2 rule 5). 5 pages state no SKU.
- Sitemap vs listing: sitemap_products_1 189 (1 customizer item dropped) vs /collections/all 141, listing a subset; nothing listing-only.
- Document types (#downloads "Document type"): Specification Sheet 188, User Guide 161, Drawings 136, Revit 81, IES Files 71, Photometric Data 19, Approvals 18, Compatible Dimmer List 13, Installation Guide 12, Certifications 5, Software 3, User Manual 1, Other 1, blank 2 (classified by title).
- Outcomes: found 188, page_only 0, unavailable 0, not_found 0. REF rows: none (TBD brand, no by-host json): new 188, gaps filled 0.
- Field counts (lighting-summary.json): name 188, description 188, image 188, sku 183, spec sheet 181, install 161, specs 139, IES 85, cert 23, catalog 0 (not published on product pages).
- Top gaps: 1) install missing on 27 pages (power supplies/legacy pages state spec sheet only); 2) certificates mostly as Tech Data text (ETL, CE), cert files on 23; 3) 7 pages with no spec sheet (alps-400-24, art-ssc-2, m300l24dc-230 have no downloads at all).
- Feed: an Acclaim product export would replace page capture (not requested yet).
