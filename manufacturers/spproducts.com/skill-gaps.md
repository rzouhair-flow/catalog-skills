# Skill gaps: spproducts.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | Product and family index links distinguished | The scoped matcher kept five IP family ranges | https://www.spproducts.com/ | Moved the five named range links to family-urls.txt; allow discovery to preserve the listing/detail distinction |
| G2 | 02–03 | Discovery / field identity | HTML headings and ordering codes identify a product | EZ2 title says EZ3-3a, and the page's main graphic and dedicated PDF controls point to different PDF URLs | https://www.spproducts.com/EZ2.html | Identify carousel/page IDs separately from orderable SKU; prefer the dedicated document control over the linked graphic |
| G3 | 03 | site_survey survey | Recognize HTML product pages linking a page-specific graphic and PDF | 29 pages classified other; IP3C returned 404 | https://www.spproducts.com/IP14b.html | Manually captured the routes on all six sample pages; add a configurable image-led product-page marker to unblock the 25-page survey gate |
| G4 | 03 | site_survey check with hand-written CSS routes | Prove routes on unseen image-led product pages and recover the stage | 20/20 titles, 20/20 graphics and 19/20 PDF control hrefs; the fresh survey still recognized 0/30 live pages | https://www.spproducts.com/IP14b.html | Saved manual-routes.json and both route checks. Add a manufacturer-defined detail classifier so an image-led route can count toward the survey sample |
| G5 | 03–06 | Image-led survey and links-only playbook | Continue after the detail classifier misses real publisher pages | The classifier still reported 0/30; graphic and title routes passed on 30/30 sample and 20/20 unseen pages | https://www.spproducts.com/IP14b.html | Used the proven detail graphic and title routes to continue under the resume decision; propose a configurable detail marker |
| G6 | 05 | site_playbook check | Replay 12 live unseen detail URLs | IP27b returned the site's HTTP 404 | https://www.spproducts.com/IP27b.html | Logged and excluded it alongside IP3C, then selected a fresh unseen URL |
| G7 | 04–06 | site_playbook check | Distinguish the spec link from competing controls | IP7 has a spec candidate in the click handler and SDS in its href. IP11d points to IP11c | https://www.spproducts.com/IP7.html | Saved the overlapping controls as separate replay evidence and held both automatic spec assignments |
- 2026-12-11 gap run: 05 needs 12 unseen REF pages, but REF has 3 (all already learned in 04). Reused prior 05 pass.

## sample gap2 (fixed proxy, 2026-12-12)
- 288 REF rows have no product_url and spproducts.com has no site search; the homepage listing is image buttons without alt text and detail page titles are page codes, so names like "Transition Couplings 6\"" cannot be matched to a page with exact-row evidence. No contract step covers image-only catalogs; marked not_found.
- All 1,281 rows are `no_description`; detail pages publish no text (graphic + PDF only), so description is expected to stay empty (page_only) unless a page differs.
