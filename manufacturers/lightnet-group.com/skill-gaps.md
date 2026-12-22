# skill gaps: lightnet-group.com
- 02: sitemap has no product pages and lists 8 US families/categories that 404 on /us/: fixed by crawling listings (US + EN categories); pack fix: discovery should flag "sitemap without product pages" and fall back to listings automatically.
- 02: product finder is a paginated per-product API (download finder, 10 articles/page, paging window capped at 11 buttons): only page 1 captured (rule 3.10, fewer pages); pack fix: an engine step to page a download-finder API once per product when SKUs are required.
- 05: capture.js article-file regex matched svg xlink:href; fixed by anchoring on the link class.
- 06: US pages publish no install guide; the EN twin page (same numeric page id, hreflang en) carries "Mounting instruction" buttons: fixed by an EN-twin pass (drain-en.sh, 126 fetches) filling only empty fields; pack fix: for multi-locale sites, check the other locale's doc buttons in 05 before declaring a field "not published".
- 06: 3 EN twin hreflang links are stale (404) and 3 failed to fetch (2 timeouts at 60 s -> gap 2.5 s, tabs 3-4).
