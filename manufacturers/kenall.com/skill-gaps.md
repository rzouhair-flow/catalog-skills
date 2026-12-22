# Skill gaps: kenall.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 03 | site_survey survey --cache-only | image + specs routes proven | image 0/27, specs 14/27 (auto routes miss .mainPhoto img and the .techSpecs table; 11 sample pages not yet cached at survey time) | https://kenall.com/Products/BHSD.htm | fixed here: playbook routes #tabpanel-1 .mainPhoto img / .techSpecs tr (05: 12/12 each). Pack: survey should try the largest product-folder img and th/td tables |
| G2 | 02 | scrape.py --discover-only | product pages from sitemap | sitemap_18.xml has 0 of 366 product pages; listings page via JS (PageEvent -> POST /DataAjax/GetDataListResults); force-click on Next hit the sticky header (navigated to /Home/Why-Kenall) | https://kenall.com/Home/Products/Product-Selector | fixed here: page-1 HTML by fetch() + the page's own NWS.Block.DataList.PageEvent for pages 2..N (lighting-disc/pager.js, multi.js). Pack: a listing-pager step in browser-capture.md |
| G3 | 02/06 | browser goto | page load < 30 s | full page load ~47 s (third-party scripts); same-origin fetch 1-4 s | https://kenall.com/Home/Products/Product-Selector | fixed here: goto only for the host tab, all capture by fetch() |
