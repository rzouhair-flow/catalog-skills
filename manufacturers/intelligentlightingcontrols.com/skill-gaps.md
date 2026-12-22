# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- catalog host intelligentlightingcontrols.com is a parked GoDaddy for-sale domain; ILC's live site is www.ilc-usa.com (Cooper/Signify).
  Gap: the queue has no "host moved" check before 01. Fix applied: 01 records both; capture uses ilc-usa.com. Logged for build_queue.py.
- 20 listing teasers carry about="/index%2Ephp/<slug>": normalized to /<slug> in 02 (same page as the sitemap URL).
- 09_etim: `group` (4/5 wrong) and `EC000133` (2/5 wrong) marked untrusted because `browse-all-sensors-switches` mixes photo sensors, dimmers, and occupancy sensors, propagating EC000133.
