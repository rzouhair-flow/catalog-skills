# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## 2026-12-13 lighting TBD lead (fixed proxy)
- Issue: tbd-sites.csv rows 46/47 sent Lumacell and Ready-Lite to tnb.ca.abb.com, which has only brand blurbs linking out to
  www.lumacell.ca / www.ready-lite.ca. Fix here: own workspace per brand host. Pack fix: TBD step 1 must follow the parent
  brand page's "Our Offering" / outbound brand links before marking MERGED onto a parent.
- Issue: Ready-Lite files photometry under the 'Other' doc group. Fix: build-results.py also routes doc titles 'NW, N heads' / photometr to IES.
