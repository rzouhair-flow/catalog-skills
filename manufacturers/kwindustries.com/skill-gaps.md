# Skill gaps: kwindustries.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 02 | scrape.py --discover-only | product URLs | not run: Crawl-delay 20 > 15 (engine cannot crawl); list taken from home nav | https://kwindustries.com/robots.txt | discovery could read a nav once without crawling |
| 2 | 03-06 | browser capture + import_browser_pages (G6) | engine HTML dir | pages captured in MCP browser (1 tab, 5 s), imported to cache | - | G6 stopgap: no --html-dir |
