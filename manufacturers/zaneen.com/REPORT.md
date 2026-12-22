# Report: zaneen.com (Zaneen, lighting TBD, 2026-12-13)

| Stage | check.md |
|---|---|
| 01_scope | pass: tier guarded (Cloudflare JS check passes in browser; /spec/* managed challenge, never fetched) |
| 02_discover | pass: 7778 = 542 family pages + 7236 SKU pages (two sitemaps) |
| 03-05 | pass: 12-page check 12/12, 0 blocks |
| 06_run | pass: 7778/7778 captured, 0 blocks |
| 07-09 | not run (lighting scope) |

## lighting run (fixed proxy lead + p1, p2, p4, p5)
- **Products:** 7236 SKU pages (models.csv) + 542 family pages; all new (no REF file for this TBD brand), gaps filled 0.
- **Brands (Partner field):** Prolicht 3100, Platek 545, Cangini & Tucci 428, Quasar 395, Icone 365, Side 265, Ole 259, Milan 226,
  Ivela 193, Knikerboker 187, others under 175; Zaneen own 141; no partner (components, drivers) 627.
- **Outcomes (lighting-results.csv):** found 7778, page_only 0, unavailable 0, not_found 0.
- **Fields filled (rows):** sku 7236, name 7777, image 7706, spec sheet 7718, install 1340, IES 1677, catalog 313, description 532, cert 0.
- **Install guide:** 26 family pages state direct install PDFs; attached to the 1314 SKUs those families list. SKU-page install guides
  are request-only (form + reCAPTCHA): recorded in products.csv evidence, never submitted. Request-only counts on pages: 2D 7174,
  Revit 6887, 3D 6318, IES 5695.
- **Description:** family pages only (meta description); SKU pages publish none (1/7236). Certificates: not published.
- **Sitemap vs listings:** family model tables list 4201 of the 7236 SKU pages; 3035 SKU pages are linked from no family page
  (components, accessories, variants).
- **Documents:** spec = /spec/model/<SKU> datasheet links (generated, Cloudflare managed challenge: recorded, never opened),
  /spec/series/ general datasheets, series PDFs; install = IG_*.pdf; IES = Photometric_*.zip; catalog = brochures.
- **Pace:** 2 s per browser, tabs 2 -> 6, same-origin fetch; lead about 1 h 50 min; 0 blocks, 0 timeouts on all 5 proxies.
- **Top gaps:** (1) request-only install/IES/Revit files: need a Zaneen feed; (2) datasheets are generated behind a managed challenge;
  (3) no SKU-level description.
- Feed ask: a Zaneen item export (itemid, partner, datasheet, install guide, IES) would replace all 7.8k page loads.
