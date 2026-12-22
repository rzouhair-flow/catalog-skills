# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| sample-1 | 02_discover | scrape.py --discover-only and browser_run_code_unsafe | Complete stage check | 33 sitemap candidates; sampled family routes have no exact product pages; catalog search is JavaScript and headless Playwright MCP was denied | https://www.milbankworks.com/products | Render the official product finder with authorized headless MCP and capture its published detail URLs |
| sample-2 | 02_discover | scrape.py --discover-only | Find real product-detail URLs in scope | Sitemap yielded 33 family or application URLs. The Product Finder required JavaScript and four Load More clicks to expose all 49 U588 results. Visible Playwright discovery yielded 57 scoped detail URLs. | https://www.milbankworks.com/products?keyword=U588 | Support a rendered listing with a tested Load More action and a per-family scope filter |
| sample-3 | 03_survey | browser capture/import | Read specifications and document links | Plain HTTP returned a Vue shell for two genuine product URLs. Captured rendered pages into the resolver cache and surveyed offline. | https://www.milbankworks.com/products/catalog/U4664-X-8502 | Add a rendered HTML input to the site survey workflow |
| sample-4 | 03_survey | site_survey survey | Identify SKU, image and sheet routes | Auto-survey missed detail H1, product gallery and Download PDF URLs. Hand-written routes found SKU and image on 30/30 and direct sheet links on 28/30. | https://www.milbankworks.com/products/catalog/U4664-X-8502 | Recognize title-as-SKU detail templates, gallery images and site-labeled download destinations |
| sample-5 | 04_playbook | site_playbook check --html-only | Learned replay has navigation instructions | Empty navigation object produced a missing-instructions result although all product fields had instructions. Replayed successfully after adding the Product Finder entry and Load More instructions. | https://www.milbankworks.com/products | Add the navigation requirement to the 04 check |
| G-gap1 | 05 (sample gap) | 05_check_12 contract | prove on 12 unseen REF pages | host has only 3 REF URLs | - | checked all 3; recorded "3/3, 12 impossible" |
| G-gap2 | 06 (sample gap) | no engine writer | `gap-results.csv` per REF row | no command joins replay JSON to REF rows | - | joined by URL in a one-off read-only inline script (same as halcolighting G8) |
