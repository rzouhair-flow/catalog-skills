# Report: airkinglimited.com

## sample gap2 run (fixed proxy)

Small-sites lead, 2026-12-12 18:18-18:26 UTC (about 8 min). New workspace. Rung 3: playwright_proxy visible browser, 1 tab, >= 10 s between loads.

| Stage | Result |
|---|---|
| 01_scope | pass: origin https://www.airkinglimited.com, 38 REF rows on 8 stated URLs |
| 02_discover | `gap2-ref-urls.txt`: 8 REF URLs (stated, not composed) |
| 03-05 | not run: no page loaded to prove a route on |
| 06_run | stopped: 5 product pages timed out at 60 s (host not answering), 3 `/product/wait5000|6000|7000/` URLs HTTP 404 |

- REF rows: 38 (no_spec_sheet 38). Output: `06_run/output/gap2-results.csv`, `06_run/output/gap2-summary.json`.
- Outcomes: found 0, page_only 0, not_found 38 (35 `blocked fixed proxy` on 5 timed-out URLs, 3 HTTP 404).
- Filled: 0/38. Blocks: 5 (timeouts, no 403/429/captcha seen). Not retried from another proxy (brief).
- Top gap: the host does not answer this proxy; a later run from another IP (coordinator's call) could fill 35 rows.
