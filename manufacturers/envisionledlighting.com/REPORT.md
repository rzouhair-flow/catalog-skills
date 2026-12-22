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

## sample gap run (fixed proxy)

Lead on fixed proxy, split mode D9 (ranges 2-5 on proxies 1, 2, 3, 5). Rung 3: playwright_proxy visible browser, 1 tab, 5 s gap, HTML-only routing; replay `--html-only` from cache.

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 59 urls (REF stated URLs; no robots.txt / sitemap, both 307 -> /404) |
| 03_survey | pass flagged: description, certificate not published (25/25); sku hand route `p.mt-3 strong + span` |
| 04_playbook | pass (fields read from `script#__NEXT_DATA__` via `json_select`) |
| 05_check_12 | pass flagged: sku/name/category/image 12/12, specs 11/12, spec_sheet 1/12, installation 2/12; values 12/12 ok |
| 06_run | pass 59/59 replayed, 0 unmatched, 0 dead |

- Rows in REF: 59 (all `unresolved`, gap no_spec_sheet+no_description)
- Outcomes: found 7, page_only 52, unavailable 0, not_found 0, not_a_product 0
- Filled: spec sheet 6, description 0, install guide 5 (1 new where REF had none), certificate 0, image 59
- REF sku = printed SKU# on 59/59 pages
- Captured per split: lead (fixed proxy) 37 incl. range 0-11 + 03/05 samples; split 2 (fixed proxy) 12; split 3 (fixed proxy) 12; split 4 (fixed proxy) 12; split 5 (fixed proxy) 11. Overlap 15 (pages the lead had cached before the split).
- Time: 01-05 about 15 min (22:38-22:52 UTC); splits 22:52-22:55 UTC; merge about 5 min.
- Blocks: 0 (no 403/429/captcha on any proxy); 404s: 0
- Output: `06_run/output/gap-results.csv`, `gap-summary.json`

Top 3 gaps (skill-gaps.md):
1. Envision publishes no product descriptions (`description` '' on 59/59; meta description is the site-wide company blurb) and no certificate files (`certifications` [] on 59/59; ETL icons only).
2. Accessories (optics 13, trims 9, display kits, bulbs) carry no spec sheet: 52/59 pages are page_only.
3. Survey `page_state` PDF route mixes install guides into spec_sheet (7/25 vs 3/25 field-exact) (G2); split overlap with pre-cached pages (G5).

## sample gap2 run (fixed proxy)

Lead on fixed proxy, split mode (ranges 2-5 on proxies 2-5). Rung 3: playwright_proxy visible browser, 1 tab, 10 s gap, HTML-only capture; replay `--html-only` from cache.

| stage | check.md |
|---|---|
| 01_scope | pass (reused) |
| 02_discover | pass 1019 urls (gap2 REF 1086 rows; 1019 stated URLs; 67 url_note rows via site search `/products?name=<SKU>`) |
| 03_survey | pass (reused; description/certificate not published) |
| 04_playbook | pass reuse, no routes changed |
| 05_check_12 | pass (reused; not re-proved, no route change) |
| 06_run | pass 1007/1007 replayed from cache, 0 unmatched; 12 pages carry no product record |

- Rows in REF: 1086 (no_description 1067, no_spec_sheet 19; 67 url_note)
- Outcomes: found 76, page_only 929, unavailable 20, not_found 61, not_a_product 0
  - no_description: found 75, page_only 913, unavailable 18, not_found 61
  - no_spec_sheet: found 1, page_only 16, unavailable 2
- Gap field filled: description 16 (all short labels, e.g. "24x24 Goof Ring", "Laser Aiming Device"), spec sheet 0
- Other fields: new install guide where REF had none 61 (60 of the 76 found rows are install-guide only); spec sheet on page 987, install guide 809, image 1005, certificate 0
- url_note rows (67): 0 resolved. 57 no exact SKU in search, 1 no SKU in REF, 1 candidate page shows another SKU (BLT-BR-MBL-12V-4) -> not_found 59;
  8 search cards list the exact SKU but the link opens a sibling SKU (slug shared by 2 products, page serves the first) -> unavailable 8
- Stated URL now shows another SKU: 2 (LED-CBT-GL-2X4-3P50-TUN-SR, LED-CBT-GL-2X2-3P35-TUN-SR) -> not_found
- Page with no product record (`__NEXT_DATA__` products empty): 12 -> unavailable
- Captured per split: lead (fixed proxy) 204 (+66 searches), split 2 204, split 3 204, split 4 204, split 5 203. Overlap 0.
- Time: 02:28-03:13 UTC lead search + capture; merge about 15 min. Blocks: 0 (no 403/429/captcha on any proxy); 404s: 0
- Output: `06_run/output/gap2-results.csv`, `gap2-summary.json`, `gap2-chunks/`, `02_discover/output/gap2-search/`

Top 3 gaps:
1. Envision publishes no real product descriptions: `description` empty on 974/1007 pages; the 33 non-empty ones are mostly short labels.
2. Duplicate slugs: 2 products share one slug and the page serves only the first, so 8 search-listed SKUs cannot be opened.
3. Many REF url_note SKUs (57/66) are not on the site at all (search returns nothing or only -PC / pack variants).
