# Report: lsicorp.com (LSI Lighting), stages 01-05

Filled from the stage outputs only. catalog: no stored rows on this machine (no baseline).

| Stage | check.md | time | rung |
|---|---|---|---|
| 01_scope | pass | ~1 min (21:54-21:55) | browser home + HTTP proof pages |
| 02_discover | pass 357 urls | ~19 min (21:55-22:14) | probe 403 at rung 1 (`-A Mozilla/5.0` home); engine discovery 5 corporate pages; browser (rung 2) walk of /lighting/products/lsi/ + 46 category pages |
| 03_survey | pass (sku added by hand) | ~3 min (22:14-22:17) | HTTP (engine headers 200 on all 50 product pages) |
| 04_playbook | pass | ~2 min (22:17-22:19) | HTTP learn replay on 7 pages |
| 05_check_12 | pass, round 2 of 3 | ~1 min (22:19-22:20) | HTTP `--html-only` |

- **Hosts and brands:** LSI Lighting = https://lsicorp.com/lighting/ (proof /brands/lsi-lighting/). Atlas, CBSF, Royston on own hosts: out of scope. Other LSI divisions are not lighting catalog.
- **Products found vs reference:** 357 product URLs (02_discover/output/product-urls.txt); reference crawl 357; set difference 0/0 (identical).

## Field map (05_check_12/output/report.json, 12 unseen pages)

| field | where / how | k/12 |
|---|---|---|
| sku | `.product_meta span.sku` (code under h1; series code for luminaires, full code for controls) | 12 |
| name | `h1.product_title` | 12 |
| description | intro `<p>` under h1 (`h1 ~ div.row .col-lg-8 p`) | 12 |
| category | `nav.woocommerce-breadcrumb a` (Home dropped) | 12 |
| image | `.woocommerce-product-gallery__image a@href` | 12 |
| specs | `#features` left column li/p + right tiles (lumens, CCT, sensors) | 11 (1 page publishes none) |
| lumens / cct | `#features span.numbers` / `span.temps` | 7 / 7 (luminaires only) |
| spec_sheet | `#downloads` list under h5 "Spec Sheets" (`:has`/`:-soup-contains`) + "Datasheet" titles | 12 |
| installation | h5 "Guides" | 8 |
| brochure | h5 "Brochures"/"Flyers" | 7 |
| ies | `#applications a[href*=TDS_IES_Files]` minus site-wide ZIP | 7 |
| bim | `#applications a[href*=bimobject]` | 5 |
| sensors | `#features span.sensor` | 4 |
| children / lifecycle / sds / etim | not published on pages (children only in spec-sheet ordering tables) | - |

Value check (values.md): 12/12 ok on 3 pages for sku, name, category, spec_sheet.

## Skill scorecard (quality / usefulness, 1-5)

| contract or command | Q | U | why |
|---|---|---|---|
| 01_scope contract | 4 | 4 | clear; brand-map step needs browser by hand |
| 02_discover contract | 3 | 4 | probe catches the 403, but rung-2 discovery has no command (G2) and probe UA differs from engine (G3) |
| `scrape.py --discover-only` | 2 | 1 | exit 0 with 5 corporate "product" pages; no start path, no category walk (G1) |
| 03_survey contract | 3 | 4 | sku-differs check caught the 0/30 sku; no check on other "proven" fields (G14) |
| `site_survey survey` | 2 | 3 | name/category/image right; sku missed (G5), specs = mega menu (G9), doc route = upload folder (G7), sample not stratified (G4) |
| `site_survey check` | 1 | 2 | cannot score hand-added routes; doc fields = any upload link (G6) |
| 04_playbook contract | 4 | 4 | checks are mechanical and good; no named learn-replay command (G12), "unseen" too narrow (G11) |
| `site_playbook check --html-only` | 4 | 5 | fast, clear traces, CSS4 `:has`/`:-soup-contains` work; img@alt read fails (G10); no families in html-only (G13) |
| 05_check_12 contract | 4 | 4 | value table forces real comparison; 3-round loop worked in 2 |
| `_tools/gate.py` | 5 | 4 | simple, correct |
| `catalog_skills.capacity` | 4 | 3 | granted instantly; no effect on a 1-job run |

## Top 3 gaps (all 15 in skill-gaps.md)
1. G1/G2: discovery cannot start at /lighting/ or walk categories; site sitemap is corporate-only. Rung-2 walk = ~50 hand calls.
2. G5/G9/G7: survey misses WooCommerce sku, calls the mega menu "specs", and keys docs on the uploads folder; recipe said proven for wrong routes.
3. G6: `site_survey check` only re-detects its own observations, so hand-fixed routes score 0 and doc fields score presence of any link.

Notes: no PDFs/images opened; the BRIEF's browser-dump stopgap was not needed (plain HTTP with engine headers worked for product pages, G8). known-sites.md lsicorp.com row updated. Browser context closed. Next step: 06_run (not run per brief).

## 06 run

- `pass 357/357` in [check.md](06_run/output/check.md). The 8 replay chunks cover all 357 discovery URLs in order. Zero 404s and zero unmatched URLs in [unmatched.tsv](06_run/output/unmatched.tsv), so there was no unmatched sample.
- Replay time 9 min 56.5 s, averaging 35.9 pages/min. Rung 1 with `DELAY=2`, zero browser tabs throughout, and zero blocks.
- G16 records the read-only uv cache that interrupted the initial gate command. The gate and replay ran with a writable cache in `/tmp`. G13 still applies to this links-only replay. The engine recorded 347 spec sheet links with unverified contents. See [skill-gaps.md](skill-gaps.md).

Coverage across all 357 pages in the replay JSON files

| Field | Pages with a value |
|---|---:|
| sku | 356/357 |
| name | 357/357 |
| description | 356/357 |
| category | 357/357 |
| image | 357/357 |
| specs | 304/357 |
| lumens | 175/357 |
| cct | 175/357 |
| spec_sheet | 347/357 |
| installation | 231/357 |
| brochure | 152/357 |
| ies | 182/357 |
| bim | 142/357 |
| sensors | 115/357 |

The replay found no SKU value for Precast Concrete Pole Bases and no description value for Banner Brackets.

## lighting

Run `runs/lighting-gaps-2026-12-13`, gap lead, fixed proxy, 2026-12-13. No 01-05 reruns, no commit.

- **A. Cache (0 live requests, 357 pages in 22 s):** playbook named the Brochures/Flyers field `brochure` (G17); renamed `catalog`. Spec-sheet route widened to sheets filed under 'Brochures' (G18); installation adds 'Miscellaneous' instructions. 05 proof: `05_check_12/output/lighting-check12.json`, 12/12 values right.
  - Per field, missing before -> after: catalog 357 -> 217, spec_sheet 10 -> 2, install 126 -> 126, sku 1 -> 1, description 1 -> 1.
  - Still missing = **not published**: those pages have no download of that type. A live spot check on 12 still-missing pages (4 per field, plain HTTP) matched the cache 12/12. Per rule 3.11 there is no browse pass, and `lighting-ref-urls.txt` is empty.
- **B. New products:** `/lighting/product-sitemap.xml` (Yoast index, not in robots; G19) lists 449 products: 92 new, 0 dropped. Snapshot `02_discover/output/lighting-sitemap-2026-12-13.txt`, list `lighting-new-urls.txt`. Captured over plain HTTP via `lighting-capture/drain.sh http` (92 loads, 2 s gap, 0 blocks): sku 92, description 91, image 92, spec 88, install 48, catalog 31. The menu walk was not redone, because the sitemap holds every URL the 55 listing pages gave.
- **Outputs:** `06_run/output/lighting-results.csv` (449 lines, one per URL key: found 240, page_only 209), `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv` (220 rows), rebuild `06_run/output/lighting-replay/build.py`.
- **Variant pages:** 0 SKUs on several URLs.
- **Gate:** `dupcheck.py lsicorp.com`: 449 URL keys, 0 repeated, 0 shared, GATE PASS.
- **Browser:** 0 page loads (rung 1 HTTP worked), 0 blocks.

DONE lsicorp.com: 449 products (new 92, gaps filled 148), 0 blocks
