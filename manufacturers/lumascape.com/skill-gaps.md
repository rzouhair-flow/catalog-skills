# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | etim_local | accurate rule & group classification | `rule` (2/5 wrong), `group` (3/5 wrong), and `EC002892` (2/5 wrong) untrusted because louver/junction-box accessories matched EC002892 via compatible-luminaire text in descriptions and propagated across `Optical accessory`, `Junction / wiring box`, and catch-all `Luminaire` groups | https://www.lumascape.com/products/accessories | add `louver|junction box` exclusions to luminaire description rules and skip group propagation on catch-all `Luminaire` and accessory groups |
