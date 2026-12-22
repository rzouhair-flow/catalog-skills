# Skill gaps: qualitytubeusa.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 01/02 | scope proof / visible Playwright | Read the real publisher page and sitemap | Homepage returned HTTP 403 and the required browser call was refused | https://qualitytubeusa.com/ | Recorded both gates as browser needed. Enable the visible Playwright tool for the run. |
| G2 | 02 | Playwright discovery | In-scope individual product URLs | The publisher exposes one matching ECN family placeholder and no detail URLs or ECN spec sheet link | https://qualitytubeusa.com/ecn/ | Moved the one URL to the family list and compared the REF against the resources index. Add an explicit placeholder status for discovery. |
| G3 | 02 | Family-page rule | Family page enumerates orderable SKUs | ECN is a “Coming soon!” placeholder without a SKU list | https://qualitytubeusa.com/ecn/ | Rechecked in visible Playwright. Retained the matched REF URL and empty product queue. |
