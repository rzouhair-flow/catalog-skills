pass 25175 urls in lighting-ref-urls.txt (859 line pages, each followed by its articles = 24,316 article pages; International EN locale).
Source: sitemap index (robots.txt Sitemap line) -> sitemap.categories (9,449 = 859 lines x 11 locales) + sitemap.products..products_4 (267,476 = 24,316 articles x 11 locales). sitemap-urls.txt = the EN set.
Sitemap vs listing: every article URL sits under one of the 859 line URLs (0 orphans, 0 lines without articles); line pages carry the article table as data-props JSON (sku, title, slug, product shot): build compares it to the sitemap.
No family-level pages in the sitemap (/en/products/<family> not listed); product browser /en/product-browser is filter UI over the same lines; /en/product-filter and /en/search are robots-closed (not used).
Document types (article downloads): Spec sheet, Installation manual, LDT/IES, ULD, 3D, Revit, EPD (certificate), Brochure / View in Catalogue (catalog); all /asset/file/<uuid>?_locale=en links.
