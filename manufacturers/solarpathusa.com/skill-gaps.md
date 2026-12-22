# Skill gaps: solarpathusa.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 03 | site_survey survey + site_playbook --html-only | model rows + spec PDFs | models + downloads only in an inline JS array (template literals `${U}/...`) on 2/16 pages; extract keeps first match per element, so children cannot be listed html-only | https://solarpathusa.com/products/bollards/ | flagged browser_only; pack: extract "all matches" option, or capture rendered DOM on rung 2 |
