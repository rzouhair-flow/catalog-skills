# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- Framer pages: `<h1>` is the "← All Products" back link, not the product name. Fixed here: name = `<title>` minus " - Gammalux".
  Pack fix: capture templates should prefer og:title/title when h1 is a nav link.
- Product pages promise "installation guides, IES, REVIT" behind the model, but link only spec sheets (15/15). Recorded as not published.
