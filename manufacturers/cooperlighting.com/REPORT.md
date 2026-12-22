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

## Run 01-06 (2026-12-11 01:50-06:10 UTC, rung 1 plain HTTP DELAY=2, 0 blocks; coordinator wrote this from the hand-back)
- 12 brands from cooperlighting.com/global/brands (Halo = halo-commercial + halo-home; corelite.com redirects in; surelites.com parked, not Cooper). Recipe (03) and playbook (04) seeded from ref-cooper, re-proven here.
- 02 pass 2,962 product pages (2,525 order-code variant pages + 437 standalone); 447 family pages in family-urls.txt, not replayed.
- 03/05 pass flagged: sku heading. Each stock code has its own variant page whose heading is the code and whose Product Details table prints the UPC; the family stock list matches the sitemap (HCD468: 84 = 84). Standalone/configurable pages publish no code.
- 06 pass 2,820/2,962; 129 stale-slug 302s replayed from the server's own redirect target into 06_run/output/redirects/ -> 2,949/2,962; 13 dead.
- Coverage /2,820: name 100%; brand 99.8%; image 99.7%; spec_sheet 97.6%; sku 2,384/2,388 variant pages; upc 84.2%; installation 70.1%; ies/bim/configurator ~8% (family pages); category, etim 0%.
- Gaps G1-G11 in skill-gaps.md (G6 sku from heading; G10 engine drops 302 targets; G11 3.8 h single fetcher).
- Next: 07 links; IES/BIM/configurator live mostly on the 447 family pages.

## lighting

Gap lead 2026-12-13, fixed proxy, plain HTTP rung 1 (2 s) + browser for verification only. 0 blocks. Aliases corelite.com, iolighting.com,
ephesuslighting.com, surelites.com merged here (QUEUE.md).

| Field | gap rows before | after | filled from |
|---|---:|---:|---|
| catalog | 3,091 | 1,030 | stored 06 resources JSON (playbook fix G12: Brochures / Selection Guides / Sell Sheets) |
| install | 1,074 | 1,030 | redirect targets (44); rest not published (no Installation group) |
| sku | 578 | 443 | redirect targets (135); rest = standalone/series pages, no code published (05 0/6) |
| spec_sheet | 210 | 71 | redirect targets (139); rest no Spec Sheets group (accessories) |
| image | 150 | 11 | redirect targets (139); rest logo only |
| description | 142 | 2 | redirect targets (140); 2 = 404 |

- Cache: 0/3,091 06 pages in this machine's `runs/_cache` (G13), so the playbook `catalog` rule was applied to each stored record's embedded resources JSON (0 requests). Proof: 12 pages, `05_check_12/output/lighting/catalog-proof.json`.
- Not published, not re-browsed: browser sample of 12 still-missing pages, rendered Resources groups = stored groups 12/12 ([browser-verify-12.md](06_run/output/lighting-capture/browser-verify-12.md)).
- Redirects: 129 old-slug gap rows collapse onto their 06 redirect target (one URL key); 11 of 13 "dead" rows now 302 to a live page (captured); 2 are 404 (`unavailable`).
- New products: today's sitemaps 3,998 brand pages; 306 new product pages = 20 in the 12 scoped brands + io-led 26 / ephesus 15 (merged aliases) + Greengate 151 / Lumiere 41 / Streetworks 29 / Nemalux 19 / Ametrix 5 (queue brands, G14). 306/306 captured with the full playbook record (25 via 302). ILC (75 pages, captured) is not on the queue line ([lighting-ilc-not-in-queue.txt](02_discover/output/lighting-ilc-not-in-queue.txt)); no iLight path on the site. Product list (`/global/product-list`) is robots-disallowed: no listing crawl.
- Results: [lighting-results.csv](06_run/output/lighting-results.csv) 3,268 URL keys (found 1,735, page_only 1,531, unavailable 2); dupcheck GATE PASS (0 repeated, 0 shared). Variant pages with the same product key: 0.
- catalog join ([lighting-catalog-join.csv](06_run/output/lighting-catalog-join.csv), 01 rows.csv 1,122 rows): url 358, brand+sku 25, family page -> child lines 30, none 709 (catalog URLs absent from today's sitemap: delisted or renamed families, or non-queue brands). No per-row catalog extract on this machine for iolighting.com (14 gap rows) / ephesuslighting.com (13): their brand pages are now in the results for a later join.
- Browse list: [lighting-ref-urls.txt](02_discover/output/lighting-ref-urls.txt) 1,942 lines (still-missing + new), 0 left to browse; capture.js / drain.sh kept for a re-capture.
- Next: 07 links.
