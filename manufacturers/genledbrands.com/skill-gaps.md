# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- Issue: every browser_run_code_unsafe call echoes the whole batch script (about 8 KB per 30 pages) into context; `require` is unavailable
  and globalThis does not persist between calls. Fix here: `06_run/output/lighting-capture/lib.js` installs the same extractor as
  `window.__glcap` in the host tab once; `gen.sh <KEY> <from> <to> <tabs>` writes a 2-3 KB call.js per 60 pages. Pack fix:
  give `_tools/browser-capture.md` an in-page lib mode (install once per tab, small batch calls).
