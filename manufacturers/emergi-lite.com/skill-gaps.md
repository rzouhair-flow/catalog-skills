# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | Emergency remote fixtures classify as `EC001957 Emergency luminaire` rather than `EC002892 Ceiling-/wall luminaire` | `Remote Fixtures` propagated `EC002892` to 15 emergency remote fixtures (1/5 `group` and 0/5 `EC002892` spot-checks OK) | `manufacturers/emergi-lite.com/09_etim/output/spot-check.md` | Prioritize `emergency`/`egress` over `wall`/`ceiling` in `EC001957` rules so emergency remote heads do not match `EC002892` |
