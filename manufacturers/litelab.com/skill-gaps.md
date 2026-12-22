# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | etim_local | accurate rule classification | `rule` (2/5 wrong) and `EC001959` (2/2 wrong) untrusted because `B-Line MR16 ... LED Replacement Lamp Downlight Multiple` matched LED-lamp rule instead of Downlight | https://www.litelab.com | exclude `downlight` from LED-lamp rules in `_shared/etim-rules/` |
