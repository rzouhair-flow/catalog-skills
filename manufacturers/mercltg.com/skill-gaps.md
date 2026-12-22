# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02_discover | scrape.py --discover-only | REF old slugs mapped | REF URLs are pre-consolidation variant slugs (60/124); discovery has no REF-redirect step, so coverage vs REF needs a manual curl -L pass (ref-redirects.tsv, at Crawl-delay 10 = ~12 min) | https://mercltg.com/product/architectural/linear/mls2-n5f/ -> /mls2-recessed/ | add a `--resolve-ref` helper that follows the site's 301s for REF URLs at the host pace |
| G2 | 03_survey | site_survey survey | spec_sheet proven | generic 'a[href] document link' 22/30: misses ?wpdmdl= (WordPress Download Manager) links and Contour's table 'DOWNLOAD' links outside <main>; fixed by hand route 30/30 | https://mercltg.com/product/essentials/surface-module-led/lm15/ | survey: treat `?wpdmdl=` as a document link; score aria-label 'SPEC SHEET' buttons |
| G3 | 04_playbook | site_playbook (html-only) | step fallbacks / jsonld | `do: jsonld` is browser-only in --html-only (returns "requires browser DOM"); no first-ok-wins between steps, so JSON-LD sku (missing on MLW2 pages) could not be a fallback; used heading CSS + extract, and a second variant for the Galaxy collection page | https://mercltg.com/product/architectural/wall-wash/mlw2-recessed/ | html evaluator: support jsonld; add `any_of` steps |
| G4 | 03/04 | (contract) | - | Crawl-delay 10 binds rung 1 while brief says DELAY=2 in 06; used DELAY=10 per rules 3.1 | https://mercltg.com/robots.txt | brief: "DELAY = max(2, Crawl-delay)" |
| G5 | 06_run | site_playbook (html-only) | sku on every page | LCKD uses a marketing layout (no <main>, no product heading; JSON-LD Product.sku 'LCKD'): heading route reads nothing, and jsonld is browser-only (G3) | https://mercltg.com/product/architectural/cove/lckd/ | same fix as G3 (html jsonld or any_of fallback) |
