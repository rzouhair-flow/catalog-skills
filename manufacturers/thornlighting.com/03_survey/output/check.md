pass (walk-through on College_2 family + article 96637268 + 12 check pages; engine survey not run, capture.js is the router)
listing: category pages = family name + link only; family pages state description, pictures, brochure, family PDF and the article list (SAP code + name) -> family fields from family pages
page_type: server_html (Plone); fetch() HTML 52 KB vs DOM on article 96637268, same Downloads portlet; 12/12 fetch pages carry it
routes: sku = article SAP code (p after h1 in #article-detail) | name = h1 after 'Family / ' | description = h2#data-sheet + div.wrapper (article), #content div.row.rowSpacer (family) |
  image = Downloads 'Picture' | spec = 'Data sheet' / 'Photometric datasheet' / 'Combination datasheet' (/object/PDF, recorded) | install = 'Installation Instruction' (/PDB/resources/manual/) |
  catalog = 'Brochure' (/PDB/resources/teaser/EN/) | ies = 'Photometric IES' (/object/LFC) | cert = CE/UKCA DoC, ENEC, RCM, DarkSky (/PDB/resources/certpdf/) | cad = Revit, dimensional sketch
