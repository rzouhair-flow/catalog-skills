pass
- Product page (VirtueMart productdetails): static server HTML == rendered page (same-origin fetch returns the doc list, description, image).
- Name/SKU: h1[itemprop=name].producttitle "Classic Surface Mount Solid State (BKSSL®) (CFM)"; Arcade 162-188 carry no code in parens (sku empty, vm_id kept).
- Description: p.producttext (Details block); short desc in .product-short-description; search alias in .product-field-type-Y.
- Docs: Downloads ul li a: Catalog Pages (product_catalog/TEKA_Brochure_*.pdf), Spec Sheet (product_submittal/specs-<id>.pdf), Photometrics (product_photometry/photometrics-<id>.zip),
  Installation Instructions (product_install/install-<id>.pdf), CAD Drawing (product_cad/dxf-<id>.zip).
- Image: a[rel=vm-additional-images] fs-<id>.png. Specs: spec/details/scale SVG images (no text table). No JSON-LD Product. Canonical = link[rel=canonical].
- Home page lists install + photometrics for the 44 luminaires only; spec sheet, description, image only on product pages -> capture product pages (rule 3.11).
