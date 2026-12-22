# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting lead p2 2026-12-13
- curl 403 (Akamai) on robots.txt/sitemap.xml: read both in the browser (own context). Fix for pack: rules 3.2 already covers; note sitemap pages carry `?page=N` while robots closes `/*?` - read as the site's own sitemap.
- Accessory listings are incomplete (31 of 67 accessory nodes linked from 8 product pages are not on any listing): capture.js stores `acc` per product; the lead builds a follow-up list after merge. Pack: capture templates could record linked child SKUs by default.
- Re-parse without reload: embed the dumped HTML in a run_code file under .playwright-mcp/ and evaluate the parse function on it (used to fix check-12 parsing, 0 extra page loads).
