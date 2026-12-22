# REPORT: lightnet-group.com (Lightnet, lighting TBD lead, fixed proxy, 2026-12-13)

## lighting run (fixed proxy)
- Stages: 01 pass (official site, bot tier open), 02 pass (212 pages), 03 pass (fetch = DOM), 04 pass (learned.txt), 05 pass (12/12), 06 pass (212/212, 0 blocks).
- Time: 09:35-10:03 UTC (about 28 min), 1 browser, 0 blocks; 340 product-page fetches (212 + 128 EN twins) + 35 listing fetches.
- Products by category (listing): pendant, surface, recessed, wall (US + EN), plus EN-only floor 19, table 7, 230V 3-phase track 9, acoustic 5, IP54 5; 48V Matric System 25 track + Midpin spots.
- Locales: 126 US pages (/us/product/) + 86 EN-only pages (/en/product/, products not on the US locale).
- Outcomes: found 212, page_only 0, unavailable 0, not_found 0. REF rows: none (no catalog gap rows for Lightnet): every product new.
- Fields filled: name 212, description 212, image 212, spec sheet 211, install 200 (86 EN-only own + 114 US via EN twin), catalog 207, IES 169, sku 205, certificate 0.
- Models: 2050 article codes (page 1 of each product's download finder; paging continues past 11 pages).
- Sitemap vs listing: sitemap has 0 product pages and 8 US listing URLs that 404; listings give all 212.
- Document types: "Spec sheet" (US catalog page), "<name> in the catalogue" (EN), "Mounting instruction <name> (<variant>)" (install), per-article PDF / LDT / DWG / IES / RFA / ULD / TXT / ROLF; all robots-closed (/documents/, /downloader/): links only.
- Top 3 gaps: (1) full article list needs the paginated download-finder API or a price-book feed; (2) no certificate documents (cETLus stated in text only); (3) 7 pages without articles (Matric System 1" tracks, Liquid Line F3, Chandelier Mirage, Liquid Baffles).
