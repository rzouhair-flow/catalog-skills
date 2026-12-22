# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13
- Sitemap holds the bare homepage loc without a trailing slash; the 02 strip turned it into an invalid list line (5380). Fix: normalise locs
  with urllib before path filtering. Logged, excluded in build-results.py.
- browser_run_code_unsafe echoes the whole script each call; lean mode (kcap-install.js + `drain.sh lean`) installs the capture function once on
  the browser object and sends only paths per batch (150 lines). Candidate for _tools/browser-capture.md.

## 09_etim (2026-12-13)
- `group` tier (3/5 right), `EC002892` (3/5 right), and `EC011012` (1/5 right) marked untrusted: broad categories (`Ceiling Fans`, `Outdoor Lighting`, `Landscape Lighting`) propagated `EC011012` Circulating fan onto fan downrods/slope adapters/light kits, `EC002892` onto outdoor posts/post lights, and `EC000301` onto glare louvers. Fix: prevent group propagation onto accessories (`downrod`, `adapter`, `louver`, `post`, `light kit`).
