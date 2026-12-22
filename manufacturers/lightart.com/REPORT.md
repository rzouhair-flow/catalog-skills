# LightArt (lightart.com) - sample gap-fill, stages 01-06

Rung 1 (plain HTTP, DELAY=2) throughout; no blocks; ~35 min wall time (06 replay 3m16s).

| stage | check.md |
|---|---|
| 01 | pass (origin https://lightart.com; single en-US site, no locales; Craft CMS) |
| 02 | pass 157 urls (184 discovered; 27 family/type landing pages -> family-urls.txt; REF 132/133 covered) |
| 03 | pass flagged: sku series (product-action-block@entry-sku) |
| 04 | pass (learned 6, check-12 = 12 unseen) |
| 05 | pass flagged: sku series; 12/12 sku/name/description/category/image/spec_sheet, catalog 11/12, installation 9/12, drawing_cad 9/12, photometrics 7/12; values.md 12/12 ok |
| 06 | pass 157/157, unmatched 0 |

Field map (05 k/12): sku `product-action-block@entry-sku` series code 12; name `h1.gallery-title` 12; description `.resources.details li|p` 12; category `h2.gallery-subtitle` (family) 12; image og:image 12; spec_sheet / installation / drawing_cad (Revit+SketchUp) / photometrics / catalog (Brochure) = `.resources.downloads li:-soup-contains(label) a.link@href` 12/9/9/7/11. Not published: specs, manual, certificate, sds, lifecycle, children, etim.

06 coverage (157 pages): sku 157, name 157, category 157, image 157, description 156, spec_sheet 143, catalog 149, drawing_cad 123, installation 113, photometrics 90. 14 without spec sheet = Artisan pendants, custom-sculpture, mobile, ribbon-wave (site lists none; checked).

REF (133 sample rows; spec 2, sku 0): 132 covered (1 = family page). Of those: sku 132 (+132, series code), spec_sheet 120 (+118), image 132. Both REF spec sheets were lighting.exchange third-party links; our run gives LightArt's own S3 PDFs for both (acoustic-box, acoustic-stratta-unlit).
