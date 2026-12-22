# lambertetfils.com skill gaps (lighting 2026-12-13)

1. Sample filter missed "Enamel copper sample" (lowercase type): 4 sample pages fetched needlessly (cost 8 s). Fix here: none needed
   (pages are page_only). Pack fix: case-insensitive product_type match when skipping Shopify sample products.
2. Document links are Google Drive file pages (drive.google.com/file/d/<id>/view), not direct PDFs. Kept as stated. Pack fix:
   links_only could map Drive view URLs to `uc?export=download&id=<id>` when a direct link is required.
