# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | `indoor-pendants` maps to `EC001743`, and `Post Top Pole` / `Post Mount Base` do not map to luminaire `EC000062` | `group` propagated `EC002892` across `indoor-pendants` (2/5 `EC002892` wrong); `post-lights` rule hit `Post Top Pole` as `EC000062` and propagated to `Post Mount Base` (2/5 `EC000062` wrong) | `manufacturers/modernforms.com/09_etim/output/spot-check.md` | Match `pendant` category names to `EC001743` before `EC002892`, and exclude `pole`/`base` from `EC000062` post-top rules |

## lighting lead p3 2026-12-13
- capture.js filter first kept only .pdf/.zip/images links and dropped the lights' Spec Sheet (/dynamic-specsheet/?download=specs5&ppid=..): fixed
  before the run (check pages re-fetched once, saved as res-c02 at real lines). Batch 000 (fans, old filter) is complete: fans use static SPECSHEET_PDF.
- Check batch c01 dump was deleted before saving: 3 listing pages (indoor-pendants, indoor-outdoor-flush-mounts, wac-home) will load a second time in the run.
- Dynamic spec sheet links carry v=<hash> and the title carries data-exp-date (one week): the URL may expire; key on ppid.
