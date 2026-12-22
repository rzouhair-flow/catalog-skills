# Skill gaps: evoralight.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 01 | scope proof | Publisher product detail pages on the assigned host | Homepage redirects to Flexfire; both detail URLs are 404 | https://evoralight.com/ | Recorded 2 successor-site leads from the Flexfire sitemap. Add a gated successor-host handoff with part-equivalence checks. |
| G2 | 01 | successor scope proof | Recheck whether the redirected publisher identifies both legacy products | The successor robots.txt disallows all paths for ChatGPT-User | https://flexfireleds.com/robots.txt | Stopped at the original scope gate, retained the two prior leads as unconfirmed, and recorded the original 404 responses. Have any successor handoff check robots before opening candidate pages. |
