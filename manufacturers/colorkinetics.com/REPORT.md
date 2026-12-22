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

## Discovery 01-05 (2026-12-11, coordinator wrote this from the agent's hand-back)
- 274 product URLs (reference 270); 9 hub pages in `family-urls.txt`. Many sitemap products are discontinued.
- Data lives in an embedded frame from www.docs.colorkinetics.com (403 to plain HTTP, robots.txt also 403); loads in the browser as the frame. Browser captures: 51 main + 41 frame pages.
- Field map k/12: name, category, image 12; children (Item Numbers) 11; lifecycle 10; installation, drawing_cad, catalog 8; specs, spec_sheet, manual, certificate 7; sku 0 (series, flagged).
- Gaps: (1) survey saw no product pages (data in the frame): frame capture added, frame routes merged by hand; (2) OPEN DECISION before 06: docs host robots unknown (403); (3) accessory tables counted as children: playbook picks luminaire Item Number columns.
- Rule breach logged (G5): one guessed URL opened (404).

## 06 (2026-12-11 06:41-07:12, rung 2 browser 5 s, product pages + their embedded frames only, 0 blocks; coordinator wrote this from the hand-back)
- 06 pass 274/274 (6 chunks, 0 unmatched, replay 0 live requests). 109 current, 165 discontinued.
- Item Numbers: 2,513 unique (792 on current pages) vs 580 catalog active rows. Spec-sheet links: 3,662 unique (1,133 current), links only; 1,612 Item Numbers paired with a sheet on their own row (529 current).
- Coverage /274: category 274; image 272; name 268; children 235; drawing_cad 188; installation 187; catalog 156; manual 151; spec_sheet 146; specs, certificate 143.
- Docs-library cross-check (/global/support/documentation): 2 product summaries and 2 product pages not reached from the 274; 15 system-component part numbers on no product page (reported, not added).
- Gaps G6-G11 in skill-gaps.md (S3 snippet host, White Light sheet column, no item-to-sheet pairing step).

## lighting run (fixed proxy, 2026-12-13 02:44-03:20 UTC)
- Stage checks: 01-06 pass (resumed; 12-11 page cache absent on this machine, so all 274 pages recaptured). `bot tier: guarded` (Akamai CDN header, docs host 403 at rung 1, 0 challenges in the browser).
- Fleet: 5 browsers (proxies 1-5). Lead: lines 0-29, 143-164, 252-273, 120 (75 pages), 5 s gap, 1 -> 4 tabs earned. Splits 1/3/4/5 the rest. 282 records, 274/274 URL keys ok, **0 blocks**.
- Results [lighting-results.csv](06_run/output/lighting-results.csv): 274 lines (found 250, page_only 24, unavailable 0, not_found 0). dupcheck: 274 URL keys, repeated 0, shared 0, **GATE PASS**. 379 Item Numbers appear on 2+ pages (variant/accessory pages, kept).
- Products 274 ([products.csv](06_run/output/products.csv)); models 7,879 Item Number rows, 2,808 unique ([models.csv](06_run/output/models.csv), each row with its own spec sheet when the frame row has one). New vs catalog: 4 (274 pages vs 270 rows, counted).

| Field | catalog gap rows | pages with it now | filled |
|---|---:|---:|---:|
| spec sheet | 270 | 218 | 218 |
| install guide | 267 | 235 | 235 |
| sku (Item Numbers) | 20 | 24 controllers | 20 (cap) |
| image | 3 | 2 of 3 | 2 (vaya/power-supply has none) |
| description | 0 | 272 | - |
| catalog / product guide | - | 218 | - |
| IES | - | 171 | - |
| certificate | - | 0 (site publishes none in frames) | - |

- Top gaps: (1) 24 pages publish no spec/install (discontinued controllers, OneSpace, Data Enabler, Vaya calculator/power supply); (2) no certificates on any page; (3) old-format frames needed a file-name spec rule (fixed, all frames re-read from cache).
