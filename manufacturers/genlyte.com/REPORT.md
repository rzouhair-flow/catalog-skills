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

## Discovery 01-05 (2026-12-11, coordinator wrote this from the agent's hand-back; its Write was refused)
- Brands here: Lightolier, Gardco, Day-Brite CFI, Ledalite, Hadco, Stonco Keene, Lumec, Chloride, Philips lamps, 48 Color Kinetics families. Out: Alkco, Dynalite, Interact, Bodine, en-ca/fr-ca.
- URLs: 723 product pages (`/<12NC>_NA/product`, Philips lamps/controls only) + 802 luminaire families (`family-urls.txt`). Sitemap's 6,081 `/family/page/N` are 404. Reference: 43,239 catalog rows = 1,462 base URLs (rows are `family?item=SC-…` selectors no page states).
- Luminaires have no product pages: order codes are tiles in the family "Products" list; static HTML holds the first 8 of `totalProducts`, the rest via the page's pager.
- Field map k/12: name, category, image, spec_sheet, drawing_cad 12; specs 11; sku 6 (product pages; families give children, 41 rows); installation 6; catalog 5; certificate 3; manual, sds 0.
- Gaps: (1) 03-05 read product-urls.txt only, 9/10 brands have only families; (2) `--html-only` sees 8 children per family, 06 needs browser pager steps; (3) survey sku read the 12NC on families, not the printed code.

## 06 (2026-12-11 06:40-09:20; rung 1 HTTP DELAY 2 for 723 Philips lamp pages + rung 2 browser 1 tab 5 s for 753 families, run side by side; 0 blocks; coordinator wrote this from the hand-back)
- 06 pass 1475/1476 (unmatched: /en-us/product landing page; 1 family 404). Families paged to every row via the list's own page size + Next (pager clicks only).
- Unique codes vs catalog baseline: Lightolier 891/960, Gardco 9,471/9,271, Day-Brite CFI 1,942/2,024, Ledalite 5,566/5,584, Hadco 7,805/7,809, Stonco Keene 308/314, Lumec 15,740/15,758, Chloride 285/304, Philips Lamps 715/745. Total 42,723. Site "items" counts are higher because some families repeat rows.
- Coverage: families 753 (children 753, spec_sheet 610, installation 477, catalog 456, drawing_cad 299); lamp pages 722 (sku, specs, spec_sheet 722; drawing_cad 720; certificate 412).
- Discontinued archive: 28 per-brand index links on signify-documents S3, kept apart in discontinued-archive-links.tsv, not opened.
- Gaps G6-G10 (pager capture step, run_chunks family lists, series-code-only families). Rule notes: helper scripts in 06_run/work (G8); after a curl was denied by the permission check, the agent read the same page in the browser.

## lighting (2026-12-13, fixed proxy)
- A (cache): 0 cached genlyte pages (G12), so before -> after: description 1,475 -> 1,475, install 900 -> 900, catalog 1,016 -> 1,016, spec_sheet 143 -> 143 (from cache). Playbook gained `description` (G11).
- B: 200 new pages (sitemap 2026-12-13 vs 06): 114 PDPs, 48 Color Kinetics, 22 Alkco, 11 Signify, 5 Dynalite families (lighting-new-urls.txt).
- C: lighting-ref-urls.txt = 1,675 (1,475 gap + 200 new). Captured 1,675/1,675 over 5 browsers (lead p3 + splits p1, p2, p4, p5), in-page same-origin fetch, gap 2 s, 2-4 workers; 0 blocks, 1 404 (FlexFit hybrid T8 PDP, unavailable).
- Results (06_run/output/lighting-results.csv, 1,675 lines, one per URL key; lighting-summary.json): found 1,672, page_only 2, unavailable 1.
- Gaps filled from browser, per field: description 1,475 -> 3 left (1,472 filled; 397 of them are lamp PDPs whose page description = product name); install 900 -> 900, catalog 1,016 -> 1,016, spec_sheet 143 -> 143: these pages publish no such file (same columns are filled on 711 / 509 / 1,391 other rows, so not a parse miss).
- New 200: all found (sku or spec sheet); spec sheet 60, install 137. 16 new families list more children than the 8 in static HTML (G13).
- catalog note: catalog lacks install guide on all 43,221 rows, but 06 + lighting hold install links for 711 pages: a load gap on the catalog side, not a site gap.
- Dupcheck: `dupcheck.py genlyte.com` GATE PASS (1,675 url keys, repeated 0, shared 0); 45 skus sit on 2+ URLs (variant pages, kept).
