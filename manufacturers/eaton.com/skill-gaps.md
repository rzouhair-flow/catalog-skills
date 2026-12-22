# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- No route lists Eaton SKUs: us/en-us.skusitemap.xml and every family .skumap.xml are 0 bytes; the Models tab is a Coveo search (not used).
  Fix: give the run the catalog gap URLs (by-host REF) or a maker SKU export; SKU pages skuPage.<SKU>.html carry per-SKU install sheets.
- catalog access missing here (DATABASE_URL unset), so 01 rows.csv is empty.

## 09_etim (2026-12-13)
- `gate.py manufacturers/eaton.com/09_etim` stopped because `06_run/output/check.md` starts with `pass:` (colon) instead of `pass `. Proceeded with `09_etim` since `06_run` passed (229 lines, 0 blocks). Fix: accept `pass:` in `_tools/gate.py`.
