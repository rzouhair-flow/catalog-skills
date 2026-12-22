# Report: delraylighting.com (Delray Lighting, sample gap-fill)

| Stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 61 urls |
| 03_survey | pass flagged: sku series (Model Number table first cell) |
| 04_playbook | pass |
| 05_check_12 | pass flagged: sku series (h1 code on pages without the table; media-squares prints none) |
| 06_run | pass 61/61 |
| 07/08 | not run (brief) |

- **Rung:** 1 (plain HTTP, 2 s; robots `*` only, no Crawl-delay). No blocks. Browser not used.
- **Hosts and brands:** delraylighting.com only, US English (`lang="en-US"`, no hreflang). WordPress + WooCommerce, Yoast sitemaps.
- **URLs:** 61 /product/ (product-sitemap.xml; discovery = sitemap; category listings show 58, none extra); 61/61 answer 200.
- **REF (58 rows):** 56 rows on product pages (55 URLs + textura 301 -> textura-iltc1-2-3; dos-circular twice); 1 category URL, 1 PDF URL not product pages. After 06: sku 53/56, spec_sheet 56/56, image 56/56 (REF had sku 0, spec sheet 0).
- **Field map (05, 12 unseen; variant product 10 / no_model_table 2):** name h1.page-title 12/12; category breadcrumb 12/12; image og:image 12/12; spec_sheet `#SpecSheets a[href], #trimsDetail a[href$=.pdf]` 12/12; installation `#instructionSheet` 12/12; sku Model Number first cell 10/10 + h1 code 1/2; children/specs Model Number table 10/10; photometrics `#photometryIES` 10/12; drawing_cad `#bimProjects` (Revit) 6/12; manual/certificate/sds/catalog/lifecycle/etim not published. 10/12 fields mapped (k/12 >= 11 on 8).
- **06 coverage (61 pages):** name/category/image 61, spec_sheet 60 (luma landing page has none), sku 56, children/specs 55 (248 listed models), installation 52, photometrics 45, drawing_cad 30.
- **Gaps:** G1 survey classes WooCommerce product pages `other`; G2 `site_survey check` CSS without `@attr` scores icon-only links 0; G3 61-URL site cannot hold 30+20+12 unseen; G4 families.csv puts listed codes in `part_url`; G5 no fallback read step.
- **Next step:** 07 links_only on the 60 spec-sheet pages; sku is a series/model code (order codes need spec-sheet ordering grids).

## lighting

- **2026-12-13, gaps-only (fixed proxy unused: no browser needed).** Gap rows 61, new products 0, blocks 0.
- **Per field, before -> after (missing on gap rows):** description 61 -> 1, catalog 61 -> 16, sku 5 -> 5, install 9 -> 9, spec_sheet 1 -> 1. Gaps filled 105, all from cache (0 browser).
- **Playbook fixes (G6):** description `.single_main_content > p` (12/12, 60/61); catalog = family brochure PDFs `#SpecSheets a[href*=brochure]` (10/12, 45/61); removed from not_published.
- **Still missing, all not published:** sku = headings with no code (4-inch clusters, armature-system, dos-grande, draft-circles, media-squares); install = empty Instruction Sheets panel or "Please Consult Factory" (9); luma = landing page without description/spec sheet; catalog = no brochure row (16). List: `02_discover/output/lighting-still-missing.csv`.
- **New products:** product-sitemap 61 = product-urls.txt; 33 category listings link 58, all known. `legacy-downloads/` pages (36 legacy categories) are discontinued download pages, not product pages: out of scope.
- **Requests:** about 103 plain HTTP at 2 s (cache was evicted, G7); final replay 0 live requests. Browse list 0 lines.
- Files: `06_run/output/lighting-results.csv` (61), `lighting-summary.json`, `lighting-replay/replay.json`, `05_check_12/output/lighting/check12.json`.
