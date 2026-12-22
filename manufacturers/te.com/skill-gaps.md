# Skill gaps: te.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 01/02 | rung 1 (curl, engine httpx pack headers) | known-sites: "1 with pack headers" | 2026-12-13 Akamai 403 "Access Denied" on robots.txt, sitemaps and product pages with the pack headers | https://www.te.com/robots.txt | fixed here: rung 2 for every step (robots + sitemaps by same-origin fetch in the visible browser); known-sites row updated |
| G2 | 02 | listing-first (rules 3.11.3) | plp listing pages state parts in bulk | /en/plp/... render "These products are currently unavailable" (TE maintenance banner 2026-12-13) and their part data comes from robots-disallowed endpoints (*/plp/*&n=, &d=, /catalog/products/en) | https://www.te.com/en/plp/terminal-blocks/Y30I4.html | none possible: 1 page per part; sitemaps are the list |
| G3 | 06 | browser-capture.md cache + run_chunks replay | cache every page, replay from cache | 235,745 pages x ~350 KB = ~80 GB cache; one run_code call per 10-15 pages = ~20k agent calls | - | fixed here: capture.js runs a background fetch loop in the tab, parses each page in-page with the 04 playbook's selectors into a links-only record (res-*.json), list rebuilt in-page from TE's sitemaps; pack: add a "parse in page" capture mode + a range loop to browser-capture.md |
| G4 | 06 | Artifact of the MCP | run_code echoes the full code | a start.js with 3,000 URLs would echo ~150 KB into the agent log | - | fixed here: URL list rebuilt in-page from the sitemaps; start.js only carries FROM/TO/SKIP ranges + a CHECK of 3 lines |
| G5 | 05 | site_playbook check --html-only | jsonld steps read JSON-LD from cached HTML | "jsonld FAIL requires browser DOM" for sku/name/category/image and read pairs for specs (0/12) though the JSON-LD is in the HTML | https://www.te.com/en/product-3-2176377-0.html | fixed here: browser_only; capture.js parses JSON-LD in the tab; pack: let --html-only parse script[type=application/ld+json] |
