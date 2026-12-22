# Full-site brief (one host, discover the WHOLE catalog). HOST, PROXY, RUN, JOB come from the prompt.

Follow `brief-lead.md` (same folder) with these overrides:
- 02 discovers EVERY product the site states, not only REF rows: every child sitemap of the sitemap index named in
  robots.txt, the category/listing pages (compare their links with the sitemap), site search, and product finder /
  selector tools (record their individual models). A product = a page for one product or product line.
- REF rows (if any, `<RUN>/by-host/<HOST>.json`): map each to the page covering its SKU or type.
- More than 300 product URLs: write `02_discover/output/product-urls.txt`, reply `READY FOR SPLITS <n>`, wait.
- Classify the site's document pages by type (spec/product bulletin, install guide, manual, certificate, drawing,
  article, case study) and attach product documents to their product.

Progress and result files follow `_shared/rules.md` 5.9 (common format).

## Output
1. `06_run/output/products.csv`: `product_url,name,category,description,spec_sheet_urls,install_guide_urls,certificate_urls,image_url,evidence`
2. `06_run/output/models.csv` when models are stated: `model,line,product_url_or_source,spec_sheet_urls,description,evidence`
3. `06_run/output/<JOB>-results.csv` for REF rows (columns as brief-lead.md).
REPORT.md: products by category, models, REF outcomes, sitemap vs listing comparison, document types, blocks.
Last line: `DONE <HOST>: <n> products, <n> models, REF <found>/<n>, <n> blocks`.
