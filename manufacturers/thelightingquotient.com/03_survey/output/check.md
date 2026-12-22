pass
- Product page /product-detail/<title>: server HTML carries the Strapi record in RSC flight data (self.__next_f.push), key "productData"; same-origin fetch == rendered page (S100/S112/S150 compared).
- Fields: title (= sku/series code), features.featureList (short description), productDetailDescription (HTML features + text), image.data[] (S3 PNGs), productAttributes (Environment, Size, Mounting, Distribution, Color, Dimming, Certifications e.g. CA T24 JA8), dataSheet (spec sheet PDF), productResources groups: Product Fact Sheets (sell sheet, scaled perf table, TM-30), LM-79 Files, Installation Files (MA-xxxx PDFs), IES Files, CAD Files.
- Meilisearch hits carry the same docs/images, but not productDetailDescription -> capture product pages (cheap fetch).
- No JSON-LD; no ETIM codes.
