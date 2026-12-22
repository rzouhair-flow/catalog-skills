# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## sample gap run (fixed proxy, 2026-12-11)

| # | stage | issue | fixed here | proposed pack fix |
|---|---|---|---|---|
| P1 | 03 | `site_survey survey` sampled 29 REF pages but counted only 15 as product: `product_url_marker` `/en/` classes the 14 `/it/product/` pages (same template) as listing/other | captured 10 more /en/ pages (sample 39) | marker per path pattern (`/<lang>/product/`), not per locale |
| P2 | 03 | survey proves spec_sheet/installation only from PDF links; Polywater TDS and instructions are HTML landing pages (`/technical-data-sheet/`, `/resource/`) | hand routes in recipe + playbook | count document landing pages under a "Related Resources" section |
| P3 | 03 | category route = JSON-LD BreadcrumbList that is Home > <product name> (repeats the name) | marked category not published | survey: reject a breadcrumb whose last item equals h1 |
| P4 | 04 | html-only `read` with `label`: the label matches the whole `<p>` group, so every link in it passes | routes by href / `:-soup-contains` link text | label should test the anchor's own text first in html-only mode |
| P5 | 04-06 | `--html-only` replay needs cached pages; browser-only host => G6 stopgap (`import_browser_pages.py`) again | capture.js + drain.sh in 06_run/output/gap-capture | `--html-dir` (G6) |
| P6 | 02 | 1 REF row on francais.polywater.com (older template: no h1, no resources) | kept in gap-ref-urls.txt, out of check-12; read at merge | - |
| P7 | 06 | `_tools/run_chunks.sh` only reads `02_discover/output/product-urls.txt`; a gap scope (gap-ref-urls.txt) cannot be replayed through it without overwriting 02's list | ran `site_playbook check --html-only --limit 100` on gap-replay-urls.txt | `URLS=` override in run_chunks.sh |
| P8 | 06 | merge audit found 6 certificate links the 05 route missed ('Approvazioni dei produttori di cavi', NSF/ANSI 61 listing) | certificate route extended (Approvazioni, NSF); replay re-run: certificate 11 -> 17 | - |
| P9 | 06 | `site_playbook check` defaults to `--limit 10` | passed `--limit 100` | say the default in the 06 contract |
