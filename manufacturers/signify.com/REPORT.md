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
- Advance only (`/advance/en-us`). 425 product URLs read from family tiles (families' totalProducts = 426, one code in 2 families); reference 429. Sitemap's 426 `*_EU/product` URLs are all 404; live pages are `*_NA/product`.
- Field map k/12: sku (`meta order_code`, printed code; 12NC kept as factory id), name, category, image, specs, spec_sheet 12; drawing_cad 11; catalog 7; installation, manual, certificate, sds 0.
- Gaps: (1) `scrape.py --discover-only` exit 2, 0 URLs: never read the Advance sitemap index from robots.txt; (2) EU sitemap URLs 404; (3) JSON-LD Product.sku is the 12NC. Consent overlay blocks the pager: paged through the DOM, consent never clicked.

## 06 (2026-12-11 06:41-06:54, rung 1 plain HTTP DELAY=2, 0 blocks; coordinator wrote this from the hand-back)
- 06 pass 425/425 (9/9 chunks, 0 unmatched). Ballast seed (/advance/en-us/solutions/ballasts, from the site menu): no product pages; 152 listed part numbers with datasheet links in 06_run/output/listed-part-numbers.csv (one-off read, G7).
- Coverage /425: name, image 425; category, specs 424; sku (printed Order code) 423; spec_sheet 420; drawing_cad 402; catalog 190; certificate 56; installation 5.
- Part numbers: 574 distinct (422 page order codes + 152 ballast codes) vs 783 catalog active Advance rows (429 dedicated + 354 parent).
- Gaps: G5 install/certificate groups rarely present; G6 gate needs `pass ` prefix; G7 no command for code-only listing pages.

## lighting (2026-12-13, lead fixed proxy)
- A (cache): 0 cached signify pages (G9), so 0 filled from cache. Playbook gained `description` = `.product-detail__product-description` (G8). lighting-still-missing.csv = all 425 gap rows.
- B: sitemap 2026-12-13 (`/advance/en-us.sitemap-index.xml`, 2 children) = the same 425 `_EU` codes as before; 40/40 family pages (in-page fetch) total 425 products (was 426; LP_CF_102128362 17 -> 16, code 929002724613 dropped from tiles, sitemap only). New: 0 (lighting-new-urls.txt empty).
- C: lighting-ref-urls.txt = 425. Captured 425/425 over 5 browsers (lead p4 0-85 + hand-off 393-424; splits p1, p2, p3, p5), in-page same-origin fetch, gap 2 s, tabs 2 -> 6; 0 blocks, 0 404.
- Gap fields before -> after (06_run/output/lighting-results.csv, 425 lines, one per URL key; lighting-summary.json): description 425 -> 2 (423 filled; the description line is the commercial product name, equal to h1 on all 423); spec_sheet 5 -> 3 (2 filled); install 420 -> 420, catalog 235 -> 235, sku 2 -> 2: those pages publish no install row, no Brochure/Additional literature row, and a blank order code (catalog stays on the same 190 pages as 06, install on 5).
- Outcomes: found 423, page_only 2 (sensor accessories 929002813706, 929003417206: no data sheet, no description).
- Dupcheck: `dupcheck.py signify.com` GATE PASS (425 url keys, repeated 0, shared 0); 1 sku on 2 URLs (one code in 2 families, variant page, kept).
