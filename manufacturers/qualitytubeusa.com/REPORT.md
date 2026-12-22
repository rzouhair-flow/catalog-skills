# Report: qualitytubeusa.com

## sample 01–06 run

| Stage | check.md | Rung |
|---|---|---|
| 01 | fail: browser needed | 1 HTTP 403, 2 refused |
| 02 | fail: browser needed | 2 refused before discovery |
| 03–06 | Gated by 01/02 | — |

- REF 1 unresolved. 0 discovery URLs captured. 06 matched count and SKU, sheet and image coverage are unavailable.
- Recovered 0 sheets. ECN remains unresolved because the publisher could not be reached in the required browser. Publication status is unknown.
- About 1 minute. Largest gap: visible Playwright is required after a 403 and this session refused the call.

## 2026-12-11 resume

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass | 2 visible Playwright, about 15 seconds of browser checks |
| 02 | fail: 0 product URLs; ECN family page says Coming soon | 2 visible Playwright, about 1 minute including sitemap checks |
| 03–06 | Gated by 02 | — |

- 02 exact URL match 1/1 against the family placeholder. 0 product URLs. REF field coverage: family code 1/1, orderable SKU 0/1, sheet 0/1, product image 0/1. [REF evidence](02_discover/output/ref-match.md)
- Recovered 0/1 sheets. The publisher marks ECN “Coming soon!” and its public spec sheet index has no ECN listing. 06 matches and field coverage are unavailable.
- Visible Playwright cleared the previous HTTP access block. The remaining gaps are a catalog placeholder and the absence of an ECN sheet link.
- Scorecard (quality/usefulness): scope 5/5, publisher and market confirmed. Discovery 4/4, browser sitemap and menu corroborated the empty detail inventory. Visible Playwright 5/5, accessed all publisher evidence at one tab.

## Family-page rule rerun

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass, carried forward | 2 |
| 02 | fail: 0 product URLs; ECN family page says Coming soon | 2 visible Playwright, about 2 seconds for the page recheck |
| 03–06 | Gated by 02 | — |

- The visible browser returned 200 for ECN. The page contains zero tables, zero PDF links, and the message “Coming soon!” It does not enumerate orderable SKUs, so the new family-page rule leaves the queue empty.
- Exact REF family URL and printed family code 1/1. Orderable SKU, sheet and product image 0/1 each. No sheet recovered. 06 has no replay coverage. [REF evidence](02_discover/output/ref-match.md)

## sample gap2 run (fixed proxy)

| Stage | check.md |
|---|---|
| 02 | gap2: pass 2 urls (REF) |
| 06 | gap2: BLOCK 0/2 |

- Rows in REF: 2 (RAC, ECN; no_spec_sheet). Outcomes: not_found 2 (reason `blocked fixed proxy`).
- Both loads failed with net::ERR_TUNNEL_CONNECTION_FAILED, again after a wait of more than 60 s. Per the brief, not retried from another proxy.
- Time about 1 min. Blocks: 1.
- Results: [gap2-results.csv](06_run/output/gap2-results.csv)
