# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 2026-12-13 | 05_check_12 | hevilite.com unreachable from local network (IPv4 timeout, AAAA only route missing); site_playbook check can't run | 12-page check done in proxy browser via capture.js fetch | engine fetch via proxy for browser-only hosts |
