# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- Sitemap misses 8 product/collection pages that listing pages link to (products/crc6-em24-jbs-b|w, products/crcu-em24-jbm,
  collections/signature/a-lamp|br-lamp|par-lamp, collections/constant/exit, collections/lampararch): added to lighting-ref-urls.txt lines 174-181.
  Fix: brief-fullsite already says compare listing links with the sitemap; capture.js keeps `links` + `carddocs` for that.
- fixed proxy stalled twice (first goto 60 s timeout; at 15:04 every fetch aborted for >60 s while direct HTTP answered in 0.4 s).
  No block page, no 403/429: treated as slow-load sign, pace +500 ms (2.5 s), tabs 1.
