# Report: lfillumination.com (sample gap-fill, 2026-12-11)

| Stage | check.md | rung | time |
|---|---|---|---|
| 01_scope | pass | HTTP | ~5 min |
| 02_discover | pass 107 urls | HTTP (engine sitemap + listings/family pages + status probe at 2 s) | ~25 min |
| 03_survey | pass flagged: sku series | browser capture (108 pages) + cache survey/check | ~25 min |
| 04_playbook | pass | cache | ~10 min |
| 05_check_12 | pass flagged: sku series (9/12; 3 pages print no code) | cache | ~3 min |
| 06_run | pass 107/107 | cache, DELAY=0 | ~1 min |

- Host https://lfillumination.com, single English site; custom PHP (not lex-cms). Products /<slug>/p<id>; families /<slug>/f<id> (listings). robots: only SemrushBot groups, no Crawl-delay.
- Rung: plain HTTP for discovery; documents (DOWNLOADS column) are JS-rendered from inline `attachedFiles` JSON, so all 108 product pages were captured in the Playwright MCP browser (11 batches, GAP 5 s, 1 tab, 0 blocks) and replayed from cache.
- URLs: sitemap 103 p + /products/ listing + 47 family pages -> 173 ids; 65 302 to home (retired), 1 duplicate slug, 1 test page -> 107. REF: 86 rows; 76 map to the 107 (72 product.php?id=N via stated canonical + 4 slug URLs); 6 retired ids (302 home); 4 are family pages (f96, f105, f107, f108).
- Field map (05 k/12): name `.product-bullets h1` 12; sku (series) h1/h2 code extract 9; description h2 12; category `#family-title` 12; image `#image-container img@src` 12; specs `.product-bullets > div` 12; spec_sheet `#spec-bullets a.resource-link` 12; installation 12; photometry (IES zip) 8; certificate (LM-79) 2; catalog (brochure) 1.
- 06 coverage (107): name/description/image/specs/spec_sheet 107; category 104; installation 104; photometry 88; sku(series) 87; catalog 19; certificate 13.
- REF gained (76 matched): spec sheet 72 -> 76 (+4; site's own /files/specsheets PDFs, REF had lighting.exchange copies); image 76; sku 0 -> 69 (series/base codes, not orderable).
- Gaps: skill-gaps.md G1-G5.
- Next: 07 links on 06 chunks; orderable SKUs only from spec-sheet ordering tables.

## lighting

- **2026-12-13, gaps-only (fixed proxy unused: browse list 0 lines).** Gap rows 94, new products 0, blocks 0.
- **Per field, before -> after (missing on gap rows):** catalog 88 -> 88, sku 20 -> 17, install 3 -> 3. Gaps filled 3 (sku: p291 TRA19B, p448 VF300, p449 VF150), 0 browser.
- **Why no browser:** runs/_cache held 0 lfi pages (G6), so the 94 gap pages were fetched by plain HTTP (2.5 s, all 200). The DOWNLOADS column is built from the page's inline `attachedFiles` JSON, so plain HTML holds every document group: 88 pages have no BROCHURE group and 3 no INSTRUCTION group = not published. Rendering in a browser would show the same data.
- **Playbook fix (G7):** sku extract accepts one leading all-caps word before the code; 05 lighting check 14 pages sku 12/14 (orig 12: 9 -> 10), 0 requests (`05_check_12/output/lighting/check12.json`).
- **Still missing, all not published:** sku = 17 pages print no code (EF coves/slots, UNIT 1-3, GloFlow, MF6, Patient Exam, 2lt Dual Trims wildcard codes); catalog 88; install 3. List: `02_discover/output/lighting-still-missing.csv`.
- **New products:** sitemap 103 + /products/ 150 links + 32 family pages (104 ids): 0 new; every unknown id is one of the 65 retired (302 home).
- **Requests:** 131 plain HTTP; replay 0 live requests. Variant pages same sku: MF300 6, MF350 3, TRA19B 2.
- Files: `06_run/output/lighting-results.csv` (94), `lighting-summary.json`, `lighting-replay/replay.json`, `02_discover/output/lighting-{new,ref}-urls.txt` (0 lines), `lighting-sitemap-2026-12-13.txt`.
