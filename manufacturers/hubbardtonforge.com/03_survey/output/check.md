pass (one PDP template, Magento PWA: page data = GraphQL getProductDetailForProductPage(urlKey) (saved in pdp-queries.json). Fields there:
name, sku, description html, short_description, media_gallery, categories, custom_attributes (hf_*: hf_installation_instructions = install PDF
paths, hf_internal_images_block = 2D/3D DWG paths, hf_custom_pdfs = custom drawing PDF, hf_safety_rating = UL|CUL), configurable variants
(sku + hf_smart_string). DOWNLOADS tab: Specifications Sheet (button -> pdpTearsheetDownload, generated in-page; clicking it froze the browser
in a print/download flow), Installation Sheet (= hf_installation_instructions on the asset CDN), Dimensional Drawing (popup of the DWG paths).
No JSON-LD; server HTML is the SPA shell.)
