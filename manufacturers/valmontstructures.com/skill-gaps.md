# Skill gaps: valmontstructures.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 02 | scrape.py --discover-only | product URLs | exit=2, 0 URLs: sitemap.xml is valmont.com corporate (no catalog); exit 2 reads like a block | https://www.valmontstructures.com/sitemap.xml | fixed: URLs from 6 US catalog listings; pack: exit code for "0 urls, not blocked" distinct from 2, and listing-link discovery |
| 2 | 03 | capacity --want fetch=1 | grant before fetch | survey (30 pages, 2 s) ran although the grant line showed fetch 0 (memory budget 0.4 GB); agent error, caught after | - | rule: gate the command on the grant in the same shell line |
