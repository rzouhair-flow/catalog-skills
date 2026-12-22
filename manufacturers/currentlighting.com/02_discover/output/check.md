pass 801 urls

- Rung 1 blocked: probe `403 home` (robots 200), engine discovery exit=2, 0 urls (summary.json). known-sites row updated.
- Rung 2 (Playwright MCP isolated context): https://www.currentlighting.com/sitemap.xml 200, XSL table "Number of URLs in this sitemap: 1039" -> sitemap-urls.txt.
- Product path observed on pages (not composed): `/<slug>/<numeric id>`, optionally under /indoor-lighting/, /outdoor-lighting/, /indoor-outdoor-lighting/. /node/<id> dropped. 801 = 617 lighting + 184 root-level (controls, drivers, surge, accessories).
- Excluded: 25 `*-family` / /Products/ landing pages and 31 category pages (they link to `/<slug>/<id>` pages; spot check: litebox-family -> 114509 and 10230168 both in sitemap).
- Sample opened: /indoor-lighting/a2led/212796 (product page: specs, spec sheet, photometry table of catalog numbers) and /nx-room-controller/6338621 (product page: specs, spec sheet). Both product pages.
- Crawl-delay: none.
- Stopgap: product-urls.txt written by hand from the browser sitemap, gap G1.
