# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 03 | site_survey survey | image + category routes | image og:image 14/30 (og missing on half the pages); category = BreadcrumbList whose only item is the product name | /product/blade/ | image img.no-lazy-load (slider first), category not published | survey: try first gallery img when og:image < 80%; reject breadcrumb == h1 |
| 03/04 | seen list | 12 unseen pages for 05 | 50-URL site: survey sample 30 + an optional site_survey check on 20 = every page seen, 0 left for check-12 | product-urls.txt | optional check list renamed optional-check-20.txt (engine survey routes only, never the playbook); 05 used 12 of those 20 | 03: skip the 20-page re-check when urls - 30 < 32 |
| 03 | survey docs | doc types by label | Downloadable Files = checkbox inputs (value = URL, label = type) incl. locale variants (_ITA/_FR/_DE/_EN-EU) | /product/linea-mesh/ | :has(label:-soup-contains(..)) input @value routes; spec sheet from the 'View spec sheet' anchor (US) | survey: read checkbox-value download lists |
