# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- Issue: capture.js spec regex `\bspec\b` missed download labels "LED Specs" (stream-dot-square) and "Specification Sheet" (wet-bpro3-slot).
  Fix here: build-results.py reclassifies spec from docs (top-level label containing "spec", not .zip). Pack fix: spec label regex
  `spec(s|ification)?\b` in capture templates.
- Issue: catalog regex "product guide" missed "QUICKSHIP Guide". Fix here: regex `guide` (install already separated by group).
- Stage 09 (`catalog_skills.etim_local`): `Stream` family group propagated `EC001743 Pendant luminaire` to recessed perimeter and Veiled Ambient Slot luminaires (3/5 wrong in group, 2/5 wrong in EC001743). Marked `group` and `EC001743` untrusted; Pack: exclude `Perimeter` and `Slot` recessed tokens from Pendant group propagation.
