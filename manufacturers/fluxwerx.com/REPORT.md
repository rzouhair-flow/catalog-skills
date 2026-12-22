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

## Run 01-06 (2026-12-11; coordinator wrote this from the hand-back)
- Rung 2 (Crawl-delay 300; LMPG platform like Lumenpulse). 02 pass 31; 05 flagged (6 check pages, small site); 06 pass 31/31. Coverage: name, image, spec_sheet, installation, photometry, CAD 31; sku, category not published. sample 32/32 covered, spec sheet 1->32.

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 31 (0 in done-urls), all `sku catalog` -> 31 URL keys, 0 repeats. New products: 0 (sitemap-fluxwerx.xml: 33 /products ids = 31 known + 30/31 that 302 to 22/25).
- runs/_cache held 0/31 pages on this machine, so the cache step needed a re-capture: 31 pages, same-origin fetch (fields equal to loaded pages on 3 compared), 1 tab, 5 s gap, 0 blocks, about 20 min. Not split over 5 browsers: 31 lines, the last 8 were already in flight when the split rule landed.
- Playbook fix G5: `catalog` field ('Other Files' row '<Family> | Product Catalog'); variant match moved to url + h1 (served HTML leaves .js-files-support text empty). 05 lighting check 12 cached pages (`05_check_12/output/lighting/`), 0 live requests; replay on 31 cached pages, 0 live requests.
- Per field, before -> after: catalog 31 -> 14 (17 filled; the 14 left are families that list only a Look Book: Fold, Inbox, Inbox Mini, Loop x2, Portal x3, Speak x4, Transom, View); sku 31 -> 31 (not published, 12/12 check pages; ask-for-feed).
- Files: `06_run/output/lighting-results.csv` (31 lines, dupcheck GATE PASS), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv`. Next: 07 links, 08 verify.
