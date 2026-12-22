# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 03-05 | site has 12 product pages: "sample = n - 12" leaves 0 to survey; check-12 cannot be unseen | surveyed all 12, 05 replays the same 12 (flagged) | contract: small-site rule (n <= 24: survey n/2, check the other half) |
| 04 | category/name live in JSON-LD BreadcrumbList; `jsonld` step needs browser DOM in --html-only | read `script[type="application/ld+json"]` text + extract regex | html-only `jsonld` step |
