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

## Run 01-06 (2026-12-11, rung 2 browser (plain HTTP and engine get 403), cache replay, 0 blocks; coordinator wrote this from the hand-back)
- Evolve = 48 series pages (EVOLVE 19 + EVOLVE ROADWAY 29) on www.led.com ("Current - GLI Brands"); no overlap with currentlighting.com. robots `*` Allow /, Content-Signal ai-train=no, use=reference; AI-crawler groups Disallow: / do not bind (D5).
- 02 pass 48; 03/05 pass flagged: sku series (orderable codes only in spec-sheet ordering grids); 06 pass 48/48.
- Coverage /48: name, description, category, image 48; sku, specs 47; spec_sheet 46; catalog 42; installation, ies 33; warranty 23.
- Gaps G1-G7 in skill-gaps.md. Agent slip: one composed URL was attempted, blocked by the permission check, nothing fetched.

## lighting
lighting gap lead 2026-12-13, fixed proxy, plus coordinator splits 1/3/4/5 and hand-offs (1b, 3b, 4b, b000). No new 01-05 stages; nothing committed.
- **A. Gaps from cache:** 0 led.com pages in `runs/_cache` on this machine (G8), so all 19 gap rows were re-fetched live. Before -> after: sku 1 -> 1, spec_sheet 2 -> 2, install 15 -> 15, catalog 6 -> 6. 0 filled: every missing field is absent on the page itself (poles/brackets list no installation manual; ECP2/EFP1/EWP1/ERHM04/EPPE list no brochure; SSS-E and brackets list no spec sheet). `02_discover/output/lighting-still-missing.csv` = the same 19 rows.
- **B. Discovery:** `https://www.led.com/sitemap.xml` answers 200 in the browser now (G9): 2,173 locs, 1,692 en (`lighting-sitemap-2026-12-13.txt`). 219 series pages (48 Evolve already done) + 1,060 `/catalog/` pages (GE lamps, ballasts, drivers). Paged listings (indoor, outdoor, controls, ballasts, lamps) = 274 links, all already in the sitemap. Brand-facet filter URLs got a Cloudflare challenge page in the browser (G10) -> strict tier, 5 s gap. `lighting-new-urls.txt` = 1,225 (171 series minus 6 `/node/` non-product pages + 1,060 catalog).
- **C. Capture:** 1,250 lines (`lighting-ref-urls.txt`), same-origin fetch() (fetch = load on 3/3 pages), 19 res files, 0 lines loaded twice, 0 blocks during capture, about 0.8 s per fetch at a 5 s gap.
- **Results** (`06_run/output/lighting-results.csv`, one line per URL key, dupcheck GATE PASS): 1,244 pages = 184 series + 1,060 catalog; found 895, page_only 349.
- **Coverage /1,244:** image 1,244; name, description 1,243 (`wlm-sku/618200` prints no heading); catalog 1,207; sku 1,176; spec sheet 912; install 573; IES 50; certificate 0 (not published).
- **Series brands (h1):** Lumination 46, Tetra 26, Daintree 18, Albeo 15, LightSweep 10, other 8; 61 print no brand (LightGRID+, signage, GE family pages). Series without a code in h1 keep sku blank (codes only in spec-sheet ordering grids).
- **Catalog pages:** sku = order code (h1), SKU # printed on 1,060/1,060; description = Features bullets, else the subtitle line (traditional lamps print no Features).
- 5 series codes repeat across sibling pages (VLA, GTX, PS7, ELWN, LRX): kept as variants, not merged.
- **Next step:** 07 links and 08 verify on the 1,244 lighting pages.

## gapfill run (fixed proxy)
gapfill host lead 2026-12-20, MCP server `browser` (fixed proxy), 1 browser, 0 commits.
- **Discovery reused:** `runs/sample-gaps-2026-12-20/02_bakeoff/disc/led.com/gemini-4-neon/method.md` (`pass`, 12/12 held-out, 40/40 survey, 0 blocks) and `05_check_12/output/check.md` (`pass flagged: sku series`).
- **Scope (`runs/sample-gaps-2026-12-20/01_gaps/gap-urls/led.com.csv`):** 1,058 distinct `/catalog/` URLs, 1,058 products (1:1). Missing input: `image 0`, `spec 0`, `desc 1,058`, `class 205`, `feat 232` (`826 desc`, `205 desc class feat`, `27 desc feat`).
- **Earlier captures reused (0 live loads):** 830 URLs (`826` `desc`-only from `06_run/output/lighting-results.csv` + `4` `feat` pages already cached in `runs/_cache/spec-resolve/` from the 2026-12-20 bake-off).
- **Live capture (`browser`, fixed proxy):** 228 remaining `feat` URLs (`02_discover/output/gapfill-ref-urls.txt`) + 1 homepage load = 229 requests via same-origin `fetch()` + `DOMParser` in isolated context (`06_run/output/gapfill-capture/res-000.json`..`res-007.json`, `progress.txt`). Pace: `strict` tier, 2 s gap, 1 tab for batch 000 (30 clean pages) -> 2 tabs earned for batches 001-007; ~10 min capture (~15 min wall time total, `02:02Z`–`02:18Z`). **228/228 HTTP 200, 0 404s, 0 errors, 0 blocks.**
- **Outcomes (`06_run/output/gapfill-results.csv`, `06_run/output/gapfill-summary.json`):** `found 1,058`, `page_only 0`, `not_product 0`, `unavailable 0`, `not_found 0`; sources: `capture 830`, `page 228`.
- **Missing fields filled:** `image 0` (0 missing), `spec 0` (0 missing), `desc 1,058/1,058`, `class_printed 0/205` (not published on led.com: 0/232 checked + 0/52 bake-off, D18), `spec_pairs 232/232` (9–24 key/value pairs/page, feeds `05_etim`). Total non-empty cells across all 1,058 rows: `image 1,058`, `spec 905`, `desc 1,058`, `class_printed 0`, `spec_pairs 232`.
- **Top gaps:** (1) `led.com` requires rung 2 browser (Cloudflare 403 on plain HTTP, existing G6); (2) `lighting-capture` did not extract `#collapseSpecification` `spec_pairs`, requiring live capture for 228 `feat` URLs; (3) no printed ETIM codes on `/catalog/` pages (205 `class` + 232 `feat` go to `05_etim`).
- **Next step:** Run `05_etim` on the 205 `class` + 232 `feat` products using `06_run/output/gapfill-results.csv` (`spec_pairs_json` ready).

## Questions
- **Description format:** `gapfill-results.csv` uses `Features & Benefits` bullets when present and `.product-family-desc` subtitle when absent (matching `lighting-results.csv` and bake-off `fields-12.csv`). Confirm if downstream ingest wants subtitle prepended to bullets.
- **Per-SKU `/node/<nid>/printable/pdf`:** Recorded as fallback in `spec_sheet_url` on loaded/cached pages lacking `#collapseOne` (`miss_spec=0` for led.com in sample gaps; confirm preference for any future spec-sheet ingest).

## gapfill resume
State: `04_scrape` COMPLETE (`DONE led.com: 1058 urls, image 0 spec 0 desc 1058 class 0 specs 232, 0 blocks`; `06_run/output/gapfill-results.csv` and `06_run/output/gapfill-summary.json` written and verified; isolated `led.com` context on `browser` closed; 0 URLs remaining). Next step: no further 04 browser session needed; commit `manufacturers/led.com/` and proceed to `05_etim` (205 `class` + 232 `feat`).
