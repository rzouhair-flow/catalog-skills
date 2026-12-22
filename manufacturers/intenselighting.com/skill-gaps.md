# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## 2026-12-13 lighting lead p1
- Issue: fixed proxy ERR_TIMED_OUT on intenselighting.com (3 tries, `commit` wait, 90 s), other sites fine (D10).
  Fix here: discovery from sitemaps only (plain HTTP allowed); capture.js written unverified with a goto-compare step for
  range agent 1. Pack fix: lead brief should let the lead hand 03-05 to the first working range agent when its proxy is D10-refused.
- Stage 09 (`_tools/gate.py`): `06_run/output/check.md` starts with `pass:` (colon instead of space), causing `gate.py` exit 1 even though `06_run` passed; proceeded with 09_etim. Pack fix: accept `pass:` in `_tools/gate.py`.
