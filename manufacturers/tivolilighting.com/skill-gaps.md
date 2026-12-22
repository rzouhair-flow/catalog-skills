# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | Group tier propagates pendant class only to suspended luminaires | `urbanprebuilt` propagated `EC001743` from `ANZIO Prebuilt` to 3 non-pendant linear/grazer fixtures (`RIDGELINE`, `MARSALA`, `MOFFETT`); 3/3 `group` and 3/5 `EC001743` spot-checks wrong | `manufacturers/tivolilighting.com/09_etim/output/spot-check.md` | Require ≥2 rule hits or mounting-type agreement before propagating `EC001743` across a category group |

## lighting 2026-12-13 (lead p3)
- Slow host (Flywheel, ~1 MB pages, 8-85 s per fetch): 60 s fetch timeout aborted 5/30 at 3 tabs. Fix here: timeout 120 s, gap +500 ms
  for one batch, re-fetch only the aborted lines (no page loaded twice). Pack: browser-capture.md default fetch timeout 120 s.
- Listing pages carry no h1: category name taken from the /tivoli-product-cat/<slug>/ URL. Pack: capture.js listing mode should
  keep the slug.
- 4 mega-menu URLs are redirect aliases (dmx-splt-8, mofett, commercial-string-light-120v, trace-pro-static-white): URL key on the final URL merged them.
