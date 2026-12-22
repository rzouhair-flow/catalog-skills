# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 1 | 06 | capture.js fetch() credentials:'include' | 200 in ~10 s | hangs: one call returned 200 after 909 s, another aborted at 100 s (Magento PHP session lock); omit = 200 in 11 s | https://www.diodeled.com/valent.html | fixed here with credentials:'omit'; _tools/browser-capture.md: default omit for public pages |
| 2 | 09_etim | `catalog_skills.etim_local` | Channels, kits, and `led-lighting-accessories` do not match or inherit luminaire classes | `rule` matched `SCONCE Channel` (`EC002892`) and `LED Tape Light Kit` (`EC002706`) (3/5 OK); `group` propagated `EC002892` to all `channels` and `EC002706` to `led-lighting-accessories` (0/5 `group`, 0/5 `EC002892`, 3/5 `EC002706`) | `manufacturers/diodeled.com/09_etim/output/spot-check.md` | Exclude `channel`/`kit`/`accessories` from luminaire rules and block `group`-tier propagation in `channels` / `*-accessories` categories |
