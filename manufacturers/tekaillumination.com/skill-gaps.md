# tekaillumination.com skill gaps (lighting, fixed proxy)

- SKU regex "last (...)" picked "BKSSL®" on Arcade pages (162-188). Fixed here: skip parens matching BKSSL / Power of 'L' / ®; keep VirtueMart id as vm_id. Pack: capture template sku filter for trademark parens.
- Sitemap lists one product under several categories (121 URLs -> 89 ids). Fixed here: dedupe on the URL id prefix, canonical recorded. Pack: note VirtueMart multi-category URLs in browser-capture.md.
