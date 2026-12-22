# Report: evenlite.com (sample gap-fill, 2026-12-11)

| Stage | check.md | rung | time |
|---|---|---|---|
| 01_scope | pass | HTTP | ~5 min |
| 02_discover | pass 146 urls | HTTP + browser (discontinued pager only) | ~35 min (mostly 96 REF redirect probes at 10 s) |
| 03_survey | pass flagged: sku not published | HTTP | ~12 min |
| 04_playbook | pass | HTTP | ~3 min |
| 05_check_12 | pass flagged: sku not published | HTTP | ~3 min |
| 06_run | pass 146/146 | HTTP, DELAY=10 | ~20 min |

- Host: https://www.evenlite.com, single en-US locale; Lighting Exchange lex-cms pages `/lex-cms/product/<id>-<slug>`. robots: `*` only, Crawl-delay 10; no Claude groups.
- URLs: 123 (lex-cms sitemap = listing total_count) + 24 discontinued (JS pager) - 1 dead (404) = 146. REF: 114/115 rows map to these URLs (96 old WP slugs via 301; 1 REF row is a PDF, BACnet.pdf).
- Field map (05 k/12; 12th page was the 404): name h2.lexcms-product-name 11/12; image img.image-gallery-image@src 11/12; spec_sheet a.lexcms-spec-sheet-button@href 11/12; description 11/12; category collections heading 11/12; specs .lexcms-product-attribute-container 11/12; installation #download-cateogry-install-guides 10/12; photometry 3/12; drawing_cad 2/12; lifecycle "Discontinued Product" badge 1/12; sku not published 0/12.
- 06 coverage (146 pages): name/description/image/spec_sheet 146; category 128; specs 128; installation 117; photometry 30; drawing_cad 29; lifecycle 23; sku 0.
- REF gained (114 matched rows): spec sheet 1 -> 114 (+113; REF's one sheet = same lighting.exchange hash as the page's own Specification PDF); image 114; sku 0 -> 0 (not published: model_code null on every page).
- Gaps: skill-gaps.md G1 (discovery ignores CDATA + nested .gz sitemap), G2 (survey calls lex-cms product pages "other").
- Next: 07 links on 06 chunks; SKUs only from spec-sheet ordering tables (configurable).

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 146 (sku 146, catalog 146, install 29; 0 in done-urls) -> 146 URL keys. New products: 0 (lex-cms sitemap 123 = product-assets listing 123, all known; 23 discontinued known via pager).
- Cache held 0 pages: listing first (rule 3.11): `/lex-cms/downloads/product-assets` (4 pages) has every active product's downloads in __NEXT_DATA__; 29 install-gap + 9 discontinued pages re-read plain HTTP. Playbook fix G3 (catalog = Sell-Sheet files), check `05_check_12/output/lighting/check.md` pass 12/12.
- Per field, before -> after: catalog 146 -> 141 (+5 sell sheets); sku 146 -> 146 (not published, model_code null); install 29 -> 29 (no Install Guides on the page).
- Browser: 0 page loads, browse list empty (every still-missing field not published; stop early). Live requests 63 plain HTTP at 10 s, 0 blocks. Variant SKUs on 2+ URLs: 0 (no SKUs).
- Files: `06_run/output/lighting-results.csv` (146, page_only), `lighting-summary.json`, `lighting-capture/listing-downloads.json` + `build-results.py`, `02_discover/output/lighting-still-missing.csv` (146), `lighting-new-urls.txt` (0), `lighting-ref-urls.txt` (empty), `lighting-sitemap-2026-12-13.txt`.
- Next: 07 links, 08 verify. Feed ask: part-number/ordering-code export per product (scope.md).
