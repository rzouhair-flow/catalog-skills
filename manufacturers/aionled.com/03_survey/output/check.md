pass sample 4/4 (fixed proxy: at401 loaded + fetch, letype, documentlibrary, systembuilder fetch): fetch_failures none, server_html (static HTML; fetched 35437 b vs loaded DOM 35752 b, same h1/h2/p/links).
walk-through: name = the product h1 after <!--/SUBNAV--> (first h1 "Linear Lighting Solutions" is the menu); tagline = next h2; description = first <p> after h1 (meta description is a site-wide boilerplate);
image = first non-svg <img> in main (e.g. ../images/products/401-dimensions.png); docs = ../specs/*.pdf|zip links: "Data Sheet" = spec, "IES Files" zip = ies, System Package / System Specification = catalog;
links under the "<X> Compatibility" h2 are other products' sheets (light engines, drivers, controllers): kept as compat, not this product's docs; specs = h3 blocks (Dimensions, Finish, 90+ CRI White ...) + speclocker icon titles.
letype.html: one section per light engine (h2/h3 + Data Sheet + IES Files pairs) -> models.csv.
