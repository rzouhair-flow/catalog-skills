# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- AreaMax and Build-Your-Own Acorn pages have an empty h1 -> name from og:title first segment (fixed in build-results.py).
  Pack fix: capture.js templates should always store og:title as name fallback.
- Per-model download links are labelled with the model code only (OMNI-40-2K, OLS-1-A1-...): kind() files them as docs/ies by
  extension; model codes go to models.csv. Pack fix: a "model-labelled link" rule in browser-capture.md.
