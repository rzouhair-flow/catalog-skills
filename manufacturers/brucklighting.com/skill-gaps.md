# brucklighting.com skill gaps (lighting 2026-12-13)

1. WooCommerce Store API (`/wp-json/wc/store/v1/products`) gave sku/name/description/image/category for all 159 products in 2 calls
   and variation SKUs in 3 calls. Fixed here: used it as the listing source (rule 3.11.1). Proposed: brief-fullsite 02 should try the
   Store API on every WooCommerce host before page capture.
2. Product pages list a shared accessory block ("JUNCTION BOX COVER": conduit canopy spec + install) on 50 pages. Fixed here: classed as
   accessory, not the product's install guide. Proposed: capture.js doc classing should use the block title, not only link text.
