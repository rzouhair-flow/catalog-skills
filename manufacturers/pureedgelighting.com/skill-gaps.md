# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | Linear suspensions with "Downlight" (direct-only beam) classify as `EC001743`, and `Mono Multipoint` canopies/track heads do not inherit `EC001743` | `rule` matched `Glide/Cirrus Downlight` suspensions as `EC001744` (2/5 wrong) and `group` propagated `EC001744`/`EC001743` to suspensions, tracks, canopies, and track heads (0/5 `group`, 2/5 `EC001744`, 2/5 `EC001743`) | `manufacturers/pureedgelighting.com/09_etim/output/spot-check.md` | Prioritize `suspension`/`pendant` over `downlight` in `EC001744` rules and block `EC001743` propagation into `Mono Multipoint` / `Track` categories |

## lighting 2026-12-13
- TBD host given as purelighting.com, but it 302s to pureedgelighting.com: workspace named after the final host (Update 2 URL key = final URL).
- dupcheck nu() keeps queries on .php pages: the sitemap's ?bc= breadcrumb copies would have counted as separate keys; dropped in discovery (bc kept only as category).
- 3 list URLs (micro_track_*) redirect to other list URLs: collapsed to one key each by the merge.
