# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| 2026-12-13 | lighting p1 | name from h1 spans ran together ("FliaTrack system"): T() appended a space only after each element | capture.js T() now prepends and appends; res-000/001 names patched | browser-capture.md text helper: pad both sides of child elements |
| 2026-12-13 | lighting p1 | G6: pages captured by in-page fetch, imported with import_browser_pages.py (no --html-dir) | drain.sh imports each batch | as G6 |
