# Skill gaps: growlite.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | `scrape.py --discover-only` | product urls | engine client 403 on home + sitemap (Cloudflare) while `curl -A Mozilla/5.0` gets 200; crawl_delay read 0.0 (only `*` group; Crawl-delay 10 sits in the ChatGPT-User group) | https://growlite.com/xmlsitemap.php | fixed here: rung 2 browser discovery; pack: read Crawl-delay from user-action agent groups too |
| G2 | 03-05 | `site_survey survey --sample 30` + 05 "12 unseen" | sample >= 25 and 12 unseen pages | site publishes 28 product pages: both bars cannot hold | https://growlite.com/xmlsitemap.php?type=products&page=1 | fixed here: survey 16 urls (13 product), 12 held back for 05; pack: for sites < 37 products, sample = n - 12 |
| G3 | 03 | `site_survey survey` | name, sku, specs routes | name = h1 'Features' (furniture), specs = dl 'Maximum Purchase' furniture; Ordering Information divTable not seen; 3 accessory pages called 'other' | https://growlite.com/og-315/ | fixed here: hand CSS routes (h2.black-line-product-title; h3:-soup-contains(...) + div.divTable rows), proven with `site_survey check` on 12 unseen |
| G4 | 03/05 | `site_survey survey` category | proven only when a real category is read | `nav[class*=breadcrumb]` 13/13 'proven' counted the bare 'Home' crumb; lamp pages print no category -> 05 category 6/10 | https://growlite.com/real-red-double-arc/ | fixed here: recipe category -> partial + not_available_when (lamp pages); pack: survey should drop crumbs equal to 'Home' before scoring |
| G5 | 09 | `etim_local --workspace` | work lights and retrofit kits stay distinct from exit signs | `group` propagated EC001955 Sign luminaire across Soft Green category onto a vaportight work light and a retrofit kit (2/2 wrong in group) | https://growlite.com/ | here: marked group and EC001955 untrusted in spot-check.md and check.md | pack: block group propagation of EC001955 onto work light / retrofit kit products |
