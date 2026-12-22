# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | etim_local | accurate rule & group classification | `group` (2/5 wrong) and `EC000481` (5/5 wrong) untrusted because `REM-MTCAB` ("Power Supply for LED Nightlights & Step Lights") matched `EC000481` and propagated to `Driver Cabinet, Power Supply` group; upgrade kits in `Downlight` also inherited `EC001744` | https://www.kirlinlighting.com | exclude `power supply|driver cabinet|upgrade kit` from luminaire rules |
