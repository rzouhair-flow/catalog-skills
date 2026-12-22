# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | Lighting control relays and `network-accessories` do not match `EC001744` downlights | `Relay Closure Output With Downlight Dimming` hit `EC001744` (`rule`: 0/1) and propagated across all 14 `network-accessories` (0/5 `group`, 0/5 `EC001744`) | `manufacturers/avi-on.com/09_etim/output/spot-check.md` | Exclude `relay`/`dimmer`/`interface` from `EC001744` downlight rules and block `group` propagation in `*-accessories` categories |
