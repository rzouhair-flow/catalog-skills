# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `python -m catalog_skills.etim_local --input ...` | `group` tier only propagates luminaire classes within homogeneous luminaire families | `Mounting` (catenary mounting arm) propagated `EC002892 Ceiling-/wall luminaire` (2/2 rule hits) and `Galvanized Reflectors` (angle reflector shade) propagated `EC001744 Downlight/spot/floodlight` (1/1 rule hit) -> 2/5 wrong in spot-check (`group` untrusted) | `https://www.bocklighting.com/products/...` | Exclude accessory/mounting/reflector categories from group propagation or require minimum rule support and accessory negative rules |
- 2026-12-13 lighting: Payload/Next.js sites keep documents in RSC flight data (media objects), not <a href>; capture.js regex over unescaped `\"` JSON. Install PDFs for Bock live on a hub page (/install-instructions), mapped by kit token: no generic route in rules for hub-to-product install mapping.
- 09_etim: `gate.py manufacturers/bocklighting.com/09_etim` exited non-zero because `06_run/output/check.md` starts with `pass:` (colon) instead of `pass ` (space). Could not edit `06_run` under 09_etim hard lines; proposed fix: accept `pass:` in `_tools/gate.py` or fix `06_run/output/check.md` first word.
