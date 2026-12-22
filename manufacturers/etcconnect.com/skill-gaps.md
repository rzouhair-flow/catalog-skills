# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `python -m catalog_skills.etim_local --input ...` | `rule` tier classifies only luminaires as EC001743 | Bare `Pendant` regex in `_shared/etim-rules/indoor.json` matched rigging hoist controllers (`Vortek Control Pendant`, `Hand Held Service Pendant`) as `EC001743 Pendant luminaire` (2/5 wrong -> `rule` untrusted) | `https://www.etcconnect.com/products/legacy/rigging/...` | Exclude `(?:control|service|hoist)\s+pendant` from `EC001743` rule (proposed in `09_etim/output/rule-proposals.json`) |
| G2 | 09_etim | `python -m catalog_skills.etim_local --input ...` | `group` tier only propagates across homogeneous product families | Single `rule` hit (`LED Drivers` -> `EC002710`) propagated across 137 unrelated products in broad category slugs `architectural-systems` and `legacy/architectural-systems` (5/5 wrong -> `group` and `EC002710` untrusted) | `https://www.etcconnect.com/products/architectural-systems/...` | Require minimum rule-match support (e.g. >=2 members and >=25% of group, or finer grouping beyond top-level category) before group-tier propagation |

## lighting 2026-12-13 (lead p4)
- No REF by-host file: full-site discovery from the single Sitemap.xml; product = tab folder (features/documentation/tech-specs), so 1 product = 1-3 pages (962 lines for 456 folders + 55 singles + 51 listings). Results builder must group lines by folder.
- All documents sit under robots-Disallowed /WorkArea/DownloadAsset.aspx: links recorded, never fetched (rule 3.1).
- Site quirk: /products/architectural-fixtures/pro-four-cell/features.aspx serves the Pro Multi-Cell page (h1 "Pro Multi-Cell"); keep as stated, flag in REPORT.
- 09_etim: `gate.py manufacturers/etcconnect.com/09_etim` exited non-zero because `06_run/output/check.md` starts with `pass:` (colon) instead of `pass ` (space). Could not edit `06_run` under 09_etim hard lines; proposed fix: accept `pass:` in `_tools/gate.py` or fix `06_run/output/check.md` first word.
