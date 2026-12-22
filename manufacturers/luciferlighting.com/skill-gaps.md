# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (lead p3)
- Session-sticky market toggle (?int=true/false): the same URL served International docs (8 links, Panelux 404) or US docs (21 links) depending on earlier requests in the session. Fix here: every fetch passes ?int= explicitly; US page stored, International links kept in res `intl`. Pack fix: 03 survey should diff a page fetched twice in one session and flag query/session toggles.
- No sitemap and no deeper product pages: 23 family/solution pages is the whole catalog; models only as spec sheet PDFs.
