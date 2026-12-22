pass (walk-through on kelsey + 12 check pages; engine survey not run, capture.js is the router)
listing: all-products is a Coveo atomic listing (shadow DOM cards: name + link only) -> every field from the product page
page_type: server_html (AEM); fetch() HTML 155 KB on kelsey carries h1, SKU subtitle, description, tech specs and all /content/dam/birchwood/ document links; 12/12 fetch pages carry them
routes: sku=.leviton-pd-skuid h2 | name=sku + h1 | description=#leviton-product-description | image=og:image (/content/dam/birchwood/product_images/) |
  specs=li.leviton-product-tech-specs-item p ("Key : Value") | spec=/product_specification/ + /continuous-run-matrix/ | install=/installation_manual/ |
  catalog=/literature/(sell-sheet|brochure|documents)/ | IES=/product_ies/*.zip | cert=none linked (tech specs state "Buy American Act (BAA) Compliant" as text)
docs elsewhere: /support/literature-center = 4 family brochures (BW165, BW165 Recessed, BWA250, BW165 FR); /solutions/bwa250-acoustic = BWA250 spec + brochure
