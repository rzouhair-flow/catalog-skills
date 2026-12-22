# Quote-ready catalog products

Use this when the result will be imported, quoted, or handed off as a usable
product list. A row is ready only when all four checks pass. Retain raw discovery
and rejected evidence separately so a later pass can recover the gaps.

| Check | Evidence needed |
|---|---|
| Quoteable part number | A complete code printed in the publisher's SKU or factory-part field, stock table, price list, or ordering section for this product and market. A model stem, example configuration, CMS ID, blank, or toolbar text such as `Copy` does not qualify. A numeric code qualifies when the publisher labels it as orderable. |
| Correct spec PDF | Download the exact link and verify a PDF response. Match the printed title or code, model, mount, region, and document role. Keep the source URL, checksum, and printed locator. A certificate, accessory sheet, room photo, instruction manual, or submittal page alone does not prove the product spec. |
| Product name and image | Capture the exact product heading and a usable product image from its feed, detail gallery, or verified sheet. Decode the image and confirm it depicts the fixture or declared variant. Exclude logos, badges, tiles, and unrelated gallery images. |
| Unique product row | Treat publisher, brand scope, and normalized quoteable code as the identity. Reconcile repeats across URL variants, shared storefronts, catalogs, and submittals. Preserve punctuation and leading zeroes. Hold conflicting code assignments. A family and its ordering options are evidence for separately published orderable children. |

## Recover the missing fields

1. **Start with publisher commerce feeds and structured product data.** Match
   the exact product and variant to its detail page. In a sample audit, feeds
   had 99.6% order-code and 100% saved-image coverage across 1,006 rows.
2. **Render only where the missing field lives.** Inspect public stock tables,
   quick-ship lists, variant controls, and price books. Reconcile the visible
   publisher total against distinct order codes and captured pages.
3. **Follow official resource indexes and download controls.** Capture the
   product-local selection and final file, including assets inside ZIPs.
   Compare the PDF role and printed model before saving a product association.
   Use native PDF text and ordering tables first. OCR only relevant scanned
   pages and corroborate the exact code. The broad example PDF pass recovered 274
   codes from 7,094 PDFs, so prioritize known ordering sections.
4. **Use the rep feed for discovery and images.** Join back to the publisher by
   exact product identity. If a configurable line has no published complete
   code, hold it and record that a rep or manufacturer order list is needed.

## Handoff

Keep one evidence row per product with publisher URL, exact part number and
locator, PDF URL and hash, image URL, and any hold reasons. Shared family assets
are eligible for a variant only when the source establishes that they apply to
the exact configuration. Report the total source rows, individual field coverage,
and how many unique rows meet all four checks on the same row. Report ambiguous
or unsupported rows as holds even when a raw field is populated. Include the
[unresolved field flags](gap-learning.md#flag-the-export) in the product export.

For local review of saved manufacturer archives, require a matching saved PDF and image receipt,
an order code, and archived text that contains the exact code. Rows lacking those
receipts stay held for reviewed recovery, including valid family files without
the exact printed code.
