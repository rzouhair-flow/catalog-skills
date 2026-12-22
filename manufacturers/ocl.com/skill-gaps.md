# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- Spec PDF stems on 9 pages say `_LED_SPED_` (site typo): sku regex must accept SPE[CD] (fixed in build-results.py).
- Hand-off overlap: split-4/5 batches were built for their full ranges before the hand-off, so 20 pages loaded twice.
  Rule 3.10 fix: a split agent should build batches of 10, not its whole range, so a hand-off can take the tail unloaded.
- fetch() 90 s abort on one page (line 80) returned st 0 with no retry; drain should list st 0 lines for re-capture.
