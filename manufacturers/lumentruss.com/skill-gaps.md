# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G3 | 09_etim | `catalog_skills.etim_local` | `Led Profiles` and `Discontinued Products` do not inherit `EC001743` from a single pendant hit, and touch/door switches do not inherit `EC000133` | 0/5 `group`, 0/5 `EC001743`, and 2/4 `EC000133` spot-checks OK after single-hit category propagation | `manufacturers/lumentruss.com/09_etim/output/spot-check.md` | Block `group`-tier propagation in `Discontinued Products` / `Profiles` categories and require ≥2 rule hits before propagating |

## lighting 2026-12-13 (fixed proxy)
- G1 Update 2 URL key drops the query string, but every LumenTruss product is /products/?<type>/<slug> (query = identity, canonical
  carries it). Fixed: dupcheck.py nu() keeps the query for lumentruss.com/products (like lutron ?sku=, zumtobel product_popup); build-results
  key() does the same. Rule text in BRIEF-update-2 still says "no query": a host exception list belongs in rules.md.
- G2 Product photo is JS-built (carousel_img); taken from the site's products feed (listing field, rule 3.11) instead of the page.
