pass (walk-through on panos.html, tecton.html, article 60819401 + 12 check pages; engine survey not run, capture.js is the router)
listing: family page index carries product name, bullets (description), photo, article no., EAN, type -> sku/name/description/image from listing data
page_type: article pages JS-built (fetch HTML 45 KB without the article no.; rendered 82 KB) -> page.goto, images/fonts not loaded
routes (article page DOWNLOADS): spec = "Data sheet" / "Family datasheet PDF" / photometric + combination datasheets (/object/PDF, record only) |
  install = "Installation Instruction" (/PDB/Ressource/manual/*.pdf) | catalog = "Brochure" (/PDB/Ressource/teaser/) | ies = "Photometric IES/LDT"
  (/object/LFC, record only) | cert = "CE / UKCA - Declaration of Conformity PDF" (/PDB/CertPDF/) | cad = 2D/3D CAD, Revit | image = "Picture"
  | specs = PRODUCT DATA table rows | sku = "Article no." (spaces removed)
family pages: brochure PDFs, LDT/IES range zips (/PDB/download/range/) = catalog / ies per family
