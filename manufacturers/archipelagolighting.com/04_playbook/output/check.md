pass
- Field routes: sku = JSON-LD Product.sku (EM/controls) or catalog-family code in page text (e.g. LRDW, LLHB320; #skuOut default config);
  name = h1; description = meta description, else JSON-LD description, else intro paragraphs; image = og:image (hero), else first product img;
  spec = "Specification Sheet"/"Data Sheet" WorkDrive link; install = "Installation Guide"; catalog = Sell Sheet / Quick Sheet / accessory catalog /
  Product Guide; IES = "IES Files"/"IES Photometric Files" (WorkDrive or /assets/ies/*.zip); cert = no per-product certificate files
  (listing marks only: cULus, DLC, FCC, RoHS, UL 924 as text).
- Pages with no own doc block (some EM drivers): spec taken from sibling family cards on other pages (famdocs card href -> spec).
- Mega menu (.ft-mm, every family's spec+IES) is removed before reading docs, so no foreign docs land on a page.
