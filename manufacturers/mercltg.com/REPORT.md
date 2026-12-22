# Report: mercltg.com (Mercury Lighting, sample gap-fill)

| Stage | check.md |
|---|---|
| 01 | pass (one US-English locale; robots no Claude group; Crawl-delay 10) |
| 02 | pass 100 urls (woocommerce = sitemap = paginated category listings; REF 119/124 via site 301s) |
| 03 | pass flagged: sku series |
| 04 | pass (learned 7, check-12 unseen across 6 categories) |
| 05 | pass flagged: sku series (12/12 sku/name/category/image/spec_sheet; 2 rounds) |
| 06 | pass 100/100 (unmatched 0) |

- Rung: plain HTTP (rung 1) throughout, DELAY=10 (robots Crawl-delay 10), 0 blocks. Time ~40 min (03:51-04:31 GMT).
- Field map (05 k/12 | 06 k/100): sku heading `main .av-special-heading-tag` series code 12 | 99; name `<title>` before " - Mercury Lighting" 12 | 100;
  category breadcrumb /product-category/ links 12 | 99 (Galaxy has none); image og:image 12 | 100;
  spec_sheet aria-label SPEC SHEET (/docs/ or ?wpdmdl=) + SEPC typo + a[href*=/specs/] 12 | 100;
  photometrics DOWNLOAD PHOTOMETRICS/IES 10 | 81; installation 3 | 26; drawing_cad (Revit/ceiling details) 2 | 25; catalog (brochure) 0 | 3.
  Not published: specs table, manual, certificate, sds, lifecycle, children (photometry table = tested configs), etim.
- REF (124 rows, sku 45, sheet 21): 119 covered (64 direct + 55 via 301 to 28 consolidated pages); 5 301 to home (discontinued, no sku/sheet in REF).
  Covered rows now with sku 118, spec sheet 119, image 119. Gains vs REF: sku +73 rows, spec sheet +98 rows. All 21 REF sheets equal the replay's sheet for that product page.
- Gaps: skill-gaps.md G1-G5.
- Next: 07_links (not run per brief).
