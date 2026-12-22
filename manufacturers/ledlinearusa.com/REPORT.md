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

## Run 01-06 (2026-12-11, rung 1 HTTP DELAY 2, 0 blocks; coordinator wrote this from the hand-back)
- NA site (global led-linear.com out). 02 pass 35 (9 family listings and 9 "not available in US" stubs moved out); 03/05 pass flagged: sku series; 06 pass 35/35.
- Coverage /35: sku, name, spec_sheet, installation, description 35; image 32; catalog 20; drawing_cad 11.
- sample REF 39: 13 gain sku, sheet, image (7 page rows + 6 PDF rows tied to the linking page); 21 PDFs no longer linked; 5 dead.

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 18 (0 in done-urls) -> 18 URL keys. No runs/_cache pages on this machine: the 18 gap pages were fetched through the playbook (`05_check_12/output/lighting/gap-18.json`, rung 1 HTTP, 2 s, now cached).
- Per field, before -> after: catalog 15 -> 15, image 3 -> 3 (gaps filled 0). Playbook mapping is right, no fix: 15 pages have no brochure link in Downloads (xoolight/xootoo "Product brochure" links point to installation-canopy-kit-4.pdf); 3 tape pages (hydra-dynamic-rgb, hydra-tunable-white, static-color) have no product image in the server HTML or the rendered page (browser check). Both are `not published` (rule 3.11).
- New products: 0. Product sitemap 35 = product-urls.txt 35; 8 JS-built family listings (browser, fixed proxy, 1 tab) list 26 US products, all known (+2 global led-linear.com, out of scope); outdoor-luminaires-1 returns HTTP 500.
- Browser: 9 pages, 0 blocks. Files: `06_run/output/lighting-results.csv` (18 lines, dupcheck GATE PASS), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv`, `lighting-ref-urls.txt` (18, not browsed further: not-published fields), `06_run/output/lighting-capture/capture.js` + `drain.sh`.
- Next: 07 links, 08 verify. Feed ask: brochures exist for only 20/35 products; ask LED Linear USA for product cards and tape images.
