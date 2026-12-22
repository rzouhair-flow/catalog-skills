# Skill gaps: lumoscielo.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 02 | scrape.py --discover-only | product URLs | all_pages; sitemap lists 2 dead (404) family URLs, misses the 2 live nav ones | https://lumoscielo.com/sitemap.xml | fixed: list from home nav; 404s in dead-urls.txt |
| 2 | 04 | site_playbook check --html-only | variant match css ".gallery" | unmatched 2/2 although class="gallery" is in the HTML (BOM-prefixed doc / parse) | https://lumoscielo.com/LumosCielo/ | fixed: match by url "/Lumos" only |
