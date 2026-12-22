# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- R-series pages (RB/RF/RH/RL/RM) have `<title>IECEx/ATEX only</title>` (placeholder). Fixed here: name = `<SKU> - <h1> (IECEx/ATEX only)` in build-results.py. Pack: name from title only when it is not a short tag; fall back to h1.
- Series pages also link other products' docs (top-hat adapter on JR/MR/NL/XR). Fixed here: own docs = /hubfs/ folder or filename carries the series token; others kept in `acc`. Pack: doc ownership by file path token for HubSpot sites.
- /product-documentation lists older revisions (2025-A1) than the series pages (2025-C01). Series page docs kept as current; documentation page used only for model (variant) labels.
