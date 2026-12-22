# Skill gaps: hubbardtonforge.com (lighting, fixed proxy, 2026-12-13)
1. Magento PWA: sitemap has 0 products, listings render client-side. Fix here: product list from the site's own GraphQL (`products(search:"")`,
   paged 200) in the host tab. Pack: catalog-scrape discovery should probe `/graphql` storeConfig on PWA Studio sites.
2. Clicking a "Specifications Sheet" button that generates a PDF in-page froze the MCP browser (all later calls queued). Fix: killed only this
   agent's chromium; never click generated-download buttons, read the handler (React onClick) instead. Pack: add to _tools/browser-capture.md.
3. pimcore_assets_host already ends in /assets: first batch doubled the path. Fixed in capture.js (encodeURI too) and res-000 offline.
4. Select-type custom attributes (hf_safety_rating UL|CUL, hf_location_rating_ul, booleans) came back empty: capture.js took the
   empty entered_attribute_value object before the option labels. Effect: listing-mark text only (cert URL is not published either
   way); install/CAD/custom PDF paths are text attributes and are complete. Fixed in capture.js for any rerun; 1,498 rows not refetched.
