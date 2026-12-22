---
name: catalog-check-existing
description: Check a product and field before discovery
---
# Check a product and field before discovery

1. From workspace root run `python3 _tools/share.py check PRODUCT_ID FIELD`.
2. Use canonical fields like image_url or specs. Review every hit including superseded and held evidence. Check any older catalog archives by exact ID. Unknown requires a fresh read-only export before scraping. Never infer a write from batch totals.
