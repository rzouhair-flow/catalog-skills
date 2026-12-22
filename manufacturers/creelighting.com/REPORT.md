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

## Run 01-06 (2026-12-11, rung 1 plain HTTP DELAY 2 for all 473 + rung 2 browser for 201 multi-tab pages, 0 blocks; coordinator wrote this from the hand-back)
- Cree Lighting on www.creelighting.com (creelightinghome.com and /fr/ out). 02 pass 473 (sitemap 537 - 36 French - 35 listing/stub pages, + 5 root-only products); 03 re-surveyed (seed recipe unusable, kept as old-recipe.json.bak); 04 seeded from 2026-12-10 playbook, re-proved; 05 12/12; 06 pass 473/473.
- Coverage /473: sku 471 (428 part codes + 43 family series); name 473; description 470; category 468; image 427; spec_sheet 204/204 tab pages (prior run typed 5); installation 358/358; ies, technical, warranty, literature ~40/40; ordering_matrix 43/43.
- Gaps G1-G5 in skill-gaps.md (JS-only document tabs need a tab-opening capture step; survey routes from a zero-page sample; C-Lite certifications step missing).

## lighting (2026-12-13, gap lead fixed proxy + splits 2-5; creelighting-canada.com MERGED here)
- Inputs: 473 gap rows (`gap-urls/creelighting.com.csv`), catalog 483 creelighting.com + 464 creelighting-canada.com rows (mid 284; counts only, no row file here): canada rows join on product key (Cree Lighting, sku) to `06_run/output/lighting-results.csv` (sku on 471/473 lines; 2 C-Lite family pages print no code).
- Cache: the 01-06 page cache was not on this machine (0/473), so step A ran on the 06 records + 12 plain-HTTP check pages (`05_check_12/output/lighting/check-12.txt`); the browser capture refilled `runs/_cache` (307 pages, panels in `#cree-captured-tabs`).
- New products: 0 (sitemap-0.xml 1,610 URLs; 32 listing pages; gwy/rod = empty stubs; dynamic-skylight, vapor-tight = 404). `lighting-new-urls.txt` empty.
- Browse: 307 pages over 5 browsers (2 -> 6 tabs, 2 s gap), 0 blocks; 31 slow-panel pages re-read at 2-3 s per tab (all filled).
- Per field, gap rows before -> after (`lighting-summary.json`): install 275 -> 115; catalog 473 -> 433; image 46 -> 39; spec_sheet 269 -> 269; description 3 -> 3; sku 2 -> 2. Gaps filled 207: install 160 + catalog 40 from the 06 records (no request), image 7 from the browser.
- Why the install gaps were already filled: `scan_done.py` globs `06_run/output/**` and `rung1/` (server-HTML replay) overwrote the tab-captured chunk values (G7). Catalog = Cree "Literature" tab (G6).
- Not published (Rule 3.10): catalog and spec_sheet on single-part pages (no Literature / Spec Sheets tab; Spec Sheets is always the first, server-rendered tab); the 115 install and 39 image gaps left are pages with no Installation tab / no photo (browser confirmed).
- Outcomes: found 173, page_only 139, not_found 161; variant pages sharing a sku: 61 lines. `dupcheck.py creelighting.com`: 473 URL keys, repeated 0, shared 0, GATE PASS.
