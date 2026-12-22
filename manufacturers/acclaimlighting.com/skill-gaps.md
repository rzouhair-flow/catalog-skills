# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
- 2026-12-13 lighting: dupcheck/merge have no engine step for capture.js res files; merged with a one-off script (scratchpad merge_accl.py: Update 2 key, empty-field update only, doctype classification incl. blank doctype by title and RFA mislabelled as Specification Sheet).
- 2026-12-13 lighting: check-12 batch took spread lines (0,16,...,185), so "lines 0-11 done" was wrong in the READY message; lines 1-11 were captured later. Say "done: <list>" not "first 12".

## 09_etim (2026-12-13)
- `group` tier (2/5 right), `EC001744` (3/5 right), and `EC001743` (0/5 right) marked untrusted: `Flex Tape` propagated `EC001743` Pendant luminaire onto LED strips and aluminum mounting channels (`Flex One SO`, `Flex 120`, `Flex 45 Degree Channel`), and broad category `LED Lights` propagated `EC001744` floodlight onto flexible linear grazers and in-ground linear fixtures. Fix: prevent group propagation on broad categories (`LED Lights`) and guard `Flex Tape` against pendant rule hits.
