# Skill gaps: i2systems.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 02 | scrape.py --discover-only | product URLs | filter all_pages, 63 sitemap URLs (flat slugs; projects, blog mixed) | https://i2systems.com/sitemap.xml | fixed here: list from home nav links; pack: discovery option to take a nav-link CSS when --include cannot express flat slugs |
| 2 | 03 | site_survey survey | sku route = product code | "partNumber" in embedded JSON = mounting bracket codes (VLA-6) on 4/4 typed pages | https://www.i2systems.com/gen4/ | fixed: sku not published; pack: survey should reject a partNumber repeated across pages / inside an accessories list |
