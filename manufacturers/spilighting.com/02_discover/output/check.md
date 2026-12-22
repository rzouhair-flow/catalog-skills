pass
- robots.txt 200 -> sitemap.xml (single urlset): 1707 URLs = 232 /Family/<slug> pages, 681 catalog-number pages (/<PREFIX><n>) + 682 numeric aliases (/<n>),
  ~110 project/case-study, news, account and info pages.
- /documents product finder: family dropdown = 231 families (documents-families.json), matches the 232 sitemap family pages (one extra family page).
- Catalog-number pages are reached from family pages (model rows a[href="/<SKU>?LS="] + spec sheet), so family pages carry sku + spec (rule 3.11: no per-SKU loads).
- lighting-ref-urls.txt = 232 family pages (sorted, https), 0 duplicates; each line = family page + its /documents?FI= page (install, IES, spec, Revit, At a Glance).
