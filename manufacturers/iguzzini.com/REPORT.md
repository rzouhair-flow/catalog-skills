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

## Run 01-06 (2026-12-11 03:10-03:39, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- Scope `/us/` (lang en-US, "iGuzzini North America"); Sistemalux and asset hosts out. 02 pass 366 product groups (from indoor/outdoor listing cards; no US sitemap, G1); 03 pass flagged: sku not published (configurable; codes only in the external Sistemalux configurator); 04 pass (downloads JSON via json_select); 05 pass 12/12; 06 pass 366/366.
- 06 coverage /366: name, category, image, specs, spec_sheet, group_code (iMaxiCode) 366; ies 331; installation 308; drawing_cad 279; catalog 52; sku 0. Links: 498 spec sheets (248 distinct).
- sample REF 226: 60 URL-matched rows gained spec_sheet + image; 97 dam.iguzzini.com REF rows (spec sheet as product URL) now tie to product pages; 46 REF URLs are 404.
- Gaps: G3/G6 first cookieless request 302s to /en/ and can poison the cache (worked around); G1 locale with no sitemap; G2/G4 survey can't see products, JSON-attribute hits overstated. Trim tabs in IES assetUrls before 07.

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 366 (0 in done-urls) + 5 new = 371 URL keys (`06_run/output/lighting-results.csv`, dupcheck GATE PASS). 0 browser loads, 0 blocks; plain HTTP rung 1, 2 s gap: 76 pages (44 families, 2 listings, sitemap, 13 recheck, 9 candidates, 2 404 families, 5 new via engine).
- Per field, before -> after: description 366 -> 103 (263 from family meta description, G8); image 8 -> 0, spec_sheet 8 -> 0, install 64 -> 58, catalog 316 -> 314 (the 8 pre-G6 rows, from final 06 c*.json, G7); sku 366 -> 366 (not published, configurator only).
- Not published (rule 3.11.4, nothing to browse; `lighting-ref-urls.txt` empty): catalog/install absent from the downloads JSON (13/13 live = 06), description absent on product pages, 23 families without meta.
- New products: 5 (`/us/sitemap.xml` now exists, G9): Sipario MV 56/73/86/122, iRound; name/category/image/specs only (no downloads section).
- Next: 07 links, 08 verify. Feed ask: ordering codes and line brochures only via the Sistemalux configurator; ask iGuzzini NA for a code feed.
