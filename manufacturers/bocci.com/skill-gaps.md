# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## 09_etim (2026-12-13)
- `rule` tier (0/5 right) and `group` tier (0/5 right) marked untrusted: pendant rule matched `Flush mount pendant anchor kit` inside `Parts` (propagating `EC001743` onto all 30 spare lamps/diffusers/batteries) and matched wall/ceiling surface fixtures (`84sp`, `57s Brass`, `100s Brass`, `28s Brass`) whose descriptions refer to Bocci glass elements as "pendant". Fix: exclude `Parts` categories from group propagation and guard pendant rule against `anchor kit` and `Wall and Ceiling` categories.
