# Catalog scrape: recover fields that are still missing

After discovery and the pilot. Rules: [rules.md](../../../../_shared/rules.md).

## Recover fields that are still missing

For spec sheets on products you already hold, run `spec-resolve` first: it
finds literature pages, catalog PDFs and identity APIs deterministically and
only hands you the rows it cannot decide.

For quote-ready products, follow the [field recovery order](quote-ready-products.md)
before widening the crawl. Keep incomplete and ambiguous rows in review.
Use the [recovery commands](recovery-commands.md) for publisher stock
tables, exact PDF or ZIP assets, one-page OCR, and scoped duplicate review.

Use [publisher recovery patterns](manufacturer-recovery.md) to diagnose
unfamiliar sites by their evidence sources and page behavior. Save the smallest
fixture that demonstrates a new pattern and the check that proves it worked.
Keep publisher-specific selectors in the run record. For unresolved order
codes or a run backed by tenant records, use the [tenant evidence workflow](tenant-evidence.md).
Return an evidence reference or an actionable next step for each requested row.

- Try up to two high-yield public sources per unresolved manufacturer group.
  Follow download tabs to the actual PDF, check the publisher's stock tables
  or price lists, or find a distributor listing that identifies the same
  manufacturer and part. Use a published SKU page or PDF page as the source.
  Reuse saved evidence and honor crawl rules for each host.
- Sample exact products across the manufacturer's template variants before
  scaling. If product HTML omits a field, try the public catalog feed, a
  manufacturer resource index, or the exact model block in an official PDF.
  Record which field and scope each source proves. Keep category rows,
  related-product items, generic wiring diagrams, and starter configurations
  out of products' verified field counts.
- A public download button can return a different file for each selection on
  the same product URL. Capture the actual file through the visible control.
  Save the product URL, method, control ID, hash, and the PDF page that
  verifies the product and document role. Verify a small sample before
  replaying the pattern.
- Inspect named Part Numbers or Stock Catalog Numbers sections before
  parsing performance tables. A fixture with selectable settings still has
  one code per published orderable item. For configured lighting, verify
  download labels against the fixture title block and distinguish document
  revisions and component codes from separately published fixture codes.
- Match model codes to exact manufacturer order listings or distributor
  rows. Preserve the manufacturer sheet and the matching order source.
  Record source URL, exact code, locator, and family identity for each
  accepted variant. Hold codes that match multiple unrelated records.
- Read the PDF's text and table layout first. Use OCR for relevant scanned
  pages. Match each complete printed code to its family and row. Keep model
  stems, samples and configuration options as evidence. Create child SKU rows
  only for complete codes, and attach specs only where their scope is clear.
- If a relevant scan has weak OCR, rerender one page at about 350 DPI and
  inspect the order panel or title block. Keep the original OCR and compare
  exact characters and field position. Require corroboration from a publisher
  page or order list for values read from OCR. Benchmark any paid vision
  model on a bounded set of labeled crops before a wider run.
- When the applicable deterministic checks are exhausted and a required field
  is still unverified, run the [bounded learning pass](gap-learning.md).
  Export an actionable flag for every gap that remains.
