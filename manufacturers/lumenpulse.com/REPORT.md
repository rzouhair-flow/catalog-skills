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

## Run 01-06 (2026-12-11, rung 2 browser at 5 s for every page (Crawl-delay 300), 0 blocks; coordinator wrote this from the hand-back)
- English North America (unprefixed paths; /fr/, /es/, ?region= excluded). 02 pass 362 (sitemap-lumenpulse.xml); 03 pass flagged: sku series; 05 pass flagged: sku series 8/12 (accepted by coordinator: the 4 misses print no series, 2 discontinued, 2 configurator codes starting blank; values 12/12 ok); 06 pass 362/362.
- Coverage /362: name, description, image 362; spec_sheet 356; specs 351; installation 340; other_docs 333; certificate 322; drawing_cad 310; catalog 291; photometry 290; sku (series) 248; lifecycle (discontinued) 77.
- sample REF 319 rows / 269 URLs: all mapped through the site's redirects (ref-map.json); spec sheet 1->319, image 319, sku 0->238 series. 98 site products not in REF.
- Gaps G1-G7 in skill-gaps.md (Crawl-delay >15 s, no redirect probe, survey misreads, no step fallback, NA lists Metric sheets only).

## lighting (fixed proxy, 2026-12-13 03:30-03:55 UTC)
- Stage checks: 01-06 pass, no 01-05 rerun. Page cache for this host was empty on this machine (0/362; G8), so step A ran on fresh pages.
- Gap rows 155 (gap-urls). Live 12-page check: **sku not published** (no configurator on 12/12: discontinued, Exenia, controls, Lumencove XT) and **catalog not published** (5/5) -> skipped page by page (rule 3.11.4).
- Browse list 23 (install/spec gap rows), same-origin fetch, 1 tab, 5 s gap, **0 blocks**. Playbook fix G9 (install under 'Technical Files'), proved 23/23 on cache.
- Per field, before -> after: install 22 -> 17, spec_sheet 6 -> 6, sku 114 -> 114 (not published), catalog 71 -> 71 (not published). Gaps filled 5 (all install, from browser; 0 from cache).
- New products: sitemap-lumenpulse.xml 362 = product-urls.txt 362 (0 new, 0 gone); /products listing JS-only (0 links). lighting-new-urls.txt empty.
- [lighting-results.csv](06_run/output/lighting-results.csv) 155 lines (found 3, page_only 152); dupcheck 155 URL keys, repeated 0, shared 0, **GATE PASS**. Variant pages kept: 44 series SKUs on 192 URLs (e.g. LACYN 16, LCRN 13).
- product_url = sitemap form /products/<id> (302s to /products/<id>/<slug>; the id is the stable key across 06 and lighting).
- Other brands of this queue row are separate hosts, not scraped here (no new 01-05): Sternberg www.sternberglighting.com, Lumca www.lumca.com, Vode www.vode.com (all LMPG platform, same playbook shape, Crawl-delay 300 -> browser), Exenia www.exenia.eu (8 product sitemaps; 37 Exenia NA products already on lumenpulse.com), ALW www.alw-inc.com (alwusa.com redirects). Each needs its own workspace.
- NA pages now list Imperial spec sheets (G10): re-run 06 before 07.
