# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## 2026-12-13 lighting lead p2
- fixed proxy gets net::ERR_TUNNEL_CONNECTION_FAILED on www.luminii.com (3 URLs) while example.com loads: proxy-level refusal. Fix here: D10, p2 dropped, lead prepared 02 list + capture.js + drain.sh from sitemap alone and handed off. Pack fix: BRIEF-tbd step 4 should say what a lead does when its own proxy cannot reach the host (hand 01-05 to the first range agent).
- capture.js is generic (all document links + og tags) because no page could be seen; the first range agent must compare fetch vs loaded page on batch 000.

## 09_etim (2026-12-13)
- `group` tier marked untrusted (3/5 right): category `Controls/PSU` propagated `EC000133` Movement sensor/presence detector from a single 1/1 rule hit onto DMX controllers/decoders (`TW-DMX`, `DDMX-5CH-RDM-PRO`, `DALI2-DT8-RGBW`). Fix: require higher rule-hit count/coverage before propagating a class across heterogeneous `Controls/PSU` categories.
