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

## lighting run (lead fixed proxy, 2026-12-13)
- Stages: 01-05 pass (lead, plain HTTP rung 1: fixed proxy browser could not reach the Leviton edge); 06 pass, browser fetch on p3/p4/p5 at 2 s, 2-6 tabs.
- Discovery: sitemap-products.xml 18,623 locs -> 18,622 URL keys; 1,260 listing pages (Coveo JS, not compared); no REF file -> full site, all counted new.
- Outcomes: 18,620 found, 2 unavailable (1221-20I, 3032-2WS). Blocks 0 (proxies 1-2 unreachable by timeouts, no block page).
- Per field (of 18,620): sku 18,620 | name 18,620 | description 18,585 | image 18,512 | specs 18,419 | install 13,384 | spec sheet 9,011 | catalog 7,515 | cert 220 | IES 15 | ETIM not published.
- Divisions: Commercial 6,037 | Industrial 3,463 | Network Solutions 3,109 | Residential 1,684 | lighting (L&C, LED strip/panels, highbay) 306 | other 14 (+ 4,007 pages with no breadcrumb).
- Variant pages: 1 SKU on 2 URLs (INFORM APP). Gaps filled vs catalog: needs a product_url join (no REF).
- Top gaps: (1) proxies 1-2 dropped by Leviton's edge silently (timeouts) - rules need an "unreachable" status; (2) listing vs sitemap compare not done (Coveo JS); (3) spec sheet on only 48% of pages - ask Leviton for a feed.

## gapfill run (fixed proxy)
- Date / wall time: 2026-12-20, 02:02-02:20 UTC (~18 min), MCP server `browser` (fixed proxy, isolated browser context, closed at end).
- Discovery: reused Dec 13 `05_check_12/output/check.md` (`pass 12/12`) + `runs/sample-gaps-2026-12-20/03_discover/leviton.com/gemini-4-neon/method.md`.
- Scope (`runs/sample-gaps-2026-12-20/01_gaps/gap-urls/leviton.com.csv`): 10,329 URLs (10,614 products). Missing counts: image 748 | spec 5,167 | desc 277 | class 3,695 | feat 7,820.
- Capture & reuse: 9,961/10,329 matched Dec 13 `lighting-capture/res-*.json` (including 429 `?alias=` URLs joined to canonical sitemap URLs without opening robots-disallowed `?alias=`, and 24 `www.leviton.com/en/products/<SKU>` 301s). Loaded 216 live pages on `browser` (1 `robots.txt` + 12 probe + 203 `gapfill-capture`: 4 `goto` for `www.leviton.com/en/products/` + 199 same-origin `fetch()` at 2,000 ms gap, tabs 1 -> 4 earned on `guarded` tier; 0 errors, 0 blocks).
- Outcomes (`06_run/output/gapfill-results.csv`, `gapfill-summary.json`): found 7,607 | page_only 2,353 | not_product 301 | unavailable 68 (63 soft-404 `/products/<sku>` + 5 robots-disallowed `?alias=` not in sitemap) | not_found 0.
- Filled per missing field (URLs / products): image 345/748 (478 prod) | spec 48/5,167 (131 prod) | desc 212/277 (217 prod) | class_printed 0/3,695 (not published, D18) | spec_pairs 7,309/7,820 (7,441 prod).
- Populated across all 9,960 live product URLs: image 9,868 (99.1%) | spec 3,911 (39.3%) | desc 9,949 (99.9%) | spec_pairs 9,800 (98.4%).
- Fixes applied over Dec 13 capture: (1) narrowed `BAD_IMG` filter to reject only placeholders/banners/site-logo (recovered 28 product images whose filenames contained `"LED Advanced Logo"`, e.g. `DSL01-1LW`, `TSL01-10W`, `66741-10W`, `ESL01-1LW`); (2) promoted `Product Bulletin` and `Techsheet` PDFs from `docs` before DAM folder check (English sorted before `_vFR.pdf`); (3) added `meta[name="description"]` fallback on live product pages when `#leviton-product-description` is empty (recovered 7 descriptions).
- Top gaps: (1) 4,878 live product URLs missing `spec` publish no spec sheet PDF on Leviton's site; (2) 301 gap URLs are non-product pages (213 category listings, 53 LED selector tool, 14 `/error-pages/404`, 6 direct PDFs, 4 direct images, 4 Coveo landings, 1 homepage); (3) 5 uncaptured `?alias=` URLs are blocked by `robots.txt` (`Disallow: /*?alias=*`).

## Questions
1. **Spec sheets absent on 4,878 live product URLs**: Request a manufacturer product feed/spec-sheet export from Leviton via sample rather than re-scraping.
2. **301 non-product URLs in sample's gap list**: Map those sample products by SKU against `manufacturers/leviton.com/06_run/output/lighting-results.csv` (18,620 SKUs) instead of scraping category/tool URLs.
3. **5 uncaptured `?alias=` URLs (`47693-8p`, `49553-bix`, `49553-krn`, `dn15s-1bw`, `mlwsb-1bw`)**: Not in `sitemap-products.xml` and disallowed by `robots.txt` (`Disallow: /*?alias=*`); confirm whether to skip or supply clean product URLs from Leviton/sample.

## gapfill resume
State: COMPLETE (`06_run` done 10,329/10,329 URLs; `gapfill-results.csv`, `gapfill-summary.json`, `REPORT.md`, and `skill-gaps.md` written; 0 blocks; `browser` isolated context closed). Next step: no capture remaining for `leviton.com` — ready for `05_etim` / coordinator merge (`DONE leviton.com: 10329 urls, image 345 spec 48 desc 212 class 0 specs 7309, 0 blocks`).
