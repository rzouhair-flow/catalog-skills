# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (lead p1)
- capture.js first draft read spec blocks from <h4>; the site uses <h3>Lumens/Physical/Trim/Finish/Electrical/Available Dimming</h3>.
  Fix here: regex on those h3 labels; batch 000 (line 0) patched at drain from its own fetched HTML (no reload). Pack fix: check spec-block heading level on the probe page before writing capture.js.
- Lutron page og:image points at the Bluehost staging host (rym.swq.mybluehost.me): build_results uses the first rambusch.com content image instead.
