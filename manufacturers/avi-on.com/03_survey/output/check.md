pass
- Product page (WP page, Elementor): server HTML == rendered page for h1, overview, parts table, doc links (same-origin fetch). goto is heavy (LiteSpeed reload + YouTube, ~50 s) -> fetch capture.
- Name = h1; SKU/models = table rows "Part Number | Name | Description"; description = text after "Product Overview" heading (fallback first long text-editor p, then meta description).
- Docs = plain <a> links: /wp-content/uploads/pdf/data-sheets/ (spec), /install-guides/ (install, many shared guides), /wire-diagram/ (wiring). Image = og:image. No JSON-LD Product.
