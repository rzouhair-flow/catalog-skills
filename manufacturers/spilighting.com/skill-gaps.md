# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 2026-12-13 | lighting | 2 browsers wrote the same 4 retries (lead r00 + split-3 res-000 retry): lead should not retry lines inside a split range; merge kept one line per key | build-results.py fill-empty merge |
