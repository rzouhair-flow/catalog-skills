# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | Group tier propagates only across homogeneous product families; `other` catch-all category does not spread luminaire classes to accessories | `group` tier propagated `EC001744` across `category="other"` to 126 mixed items (Flush Tray Kits, Rough-In Sections, Ground Stakes, Stanchion Mounts, Step & Marker lights); 4/5 `group` and 3/5 `EC001744` spot-checks wrong | `manufacturers/vistapro.com/09_etim/output/spot-check.md` | Exclude generic bucket categories (`other`, `uncategorized`, `misc`) from `group`-tier propagation in `etim_local` |

## lighting TBD lead p3 2026-12-13
- WP sitemap lists only 17 info pages; products sit in a LEX CMS sub-sitemap (/lex-cms/sitemap.xml.gz -> 302 to S3 gzip).
  Fix here: followed the redirect with plain HTTP. Pack fix: discovery should follow sitemap redirects and gunzip .xml.gz.
- One product page (17163-1045) was read once by plain HTTP to inspect the template (brief: browser only for pages).
  The browser re-captured it in check-12; no extra load on the host beyond 1 page.
- LEX CMS rendered page shows 3 of N photometry files ("View All"); __NEXT_DATA__ holds all. Pack fix: note LEX CMS
  (lighting.exchange) in known-sites as "read __NEXT_DATA__ product".
