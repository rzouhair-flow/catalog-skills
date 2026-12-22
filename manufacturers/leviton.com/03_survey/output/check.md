pass (walk-through on /products/2753 + 12 check pages over plain HTTP; engine survey not run, capture.js is the router)
listing: none (Coveo atomic listings: name + link only, JS-built) -> every field from the product page
page_type: server_html (AEM), ~690 KB, 3-4.5 s per page over plain HTTP; JSON-LD IndividualProduct carries name + short description only
routes: sku=.leviton-pd-skuid h2 | name=h1 | description=#leviton-product-description | image=og:image (/content/dam/leviton/<division>/product_images/) |
  category=breadcrumb after Home > Products | specs=li.leviton-product-tech-specs-item p ("Key : Value") |
  docs=a[href*="/content/dam/"] typed by link title "Click here to download <Type> - ..." + DAM folder:
  spec (product_specification, product-specifications, Data Sheet, Product Specification, Product Bulletin) | install (instruction_sheet, Installation Sheet/Guide) |
  catalog (brochure, line_cards, Catalog) | IES (.ies) | cert (certif/declaration/UL/CSA) | other (dimensional_drawing, wiring_diagram, 2D/3D models)
skip: /content/dam/leviton/support/ forced-labour report (on every page)
etim: not published (12 check pages, HTML + JSON-LD)
