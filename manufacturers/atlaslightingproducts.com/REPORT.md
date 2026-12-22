# atlaslightingproducts.com report

## lighting run (fixed proxy)
- Stages 01-06 pass (`_tools/gate.py --status`). bot tier open; WordPress/WooCommerce (WP Engine + Cloudflare), LSI brand.
- Discovery: product-sitemap 228 = WC Store API 228 (identical set); listing pages = category views of the same; no product finder.
- Capture: 228 cheap same-origin fetches, lead alone (coordinator: RAM tight), ~10 min, 0 blocks.
- Products by category (top): Wall Lights 28, Area Lighting 27, Commercial 26, Origin LED 25, Flood Lighting Brackets 21, Flood Lights 19, High Bays 14, Wet Location 13.
- Models: 419 (227 SKUs + 192 IES-hub models).
- Outcomes: found 225, page_only 3. Gaps filled vs catalog: n/a (no by-host REF; catalog gap rows 540, miss_install 528).
- Per field: spec sheet 224, install guide 128 (all luminaires; brackets/accessories publish none), IES 114, catalog/brochure 33, image 226, description 227, certificate 0.
- Document types: Specsheets (cut sheets, emergency driver sheets), Guides (installation/instruction sheets; controls matrix and positioning guide -> catalog), Miscellaneous (IES zip/.ies, sell sheets), Brochures, Flyers; hubs: literature library 26, IES files 202.
- Top gaps: 1) certificates not published (DLC page is a list only); 2) install guides absent on ~100 accessory pages (not published); 3) catalog gap rows need a by-host REF to count fills.
