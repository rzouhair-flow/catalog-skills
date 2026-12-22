# Skill gaps: two.parts

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 02 | scrape.py --discover-only | product URLs | filter all_pages, 30 flat WordPress page slugs | https://two.parts/ | fixed: kept the 16 the home nav links as products |
| 2 | 03 | site_survey survey | spec_sheet, name, image proven | name/image not found; spec PDF ("Cut Sheets + Install Guide") typed installation; footer catalog PDF proven as catalog (furniture); breadcrumb = product name as category | https://two.parts/helium/ | fixed by hand routes; pack: furniture check should catch a PDF identical on every sampled page |
| 3 | 04 | site_playbook check --html-only | #product-details a[...] matches | 0/2: links sit in a malformed table (<td> unclosed) the HTML parser re-parents | https://two.parts/helium/ | fixed: unscoped a[href*="/TwoParts_"]; pack: note html-only parser re-parenting of broken tables |
