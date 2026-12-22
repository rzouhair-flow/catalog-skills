# Report: panasonic.com

## sample gap run (fixed proxy)

2026-12-11, 22:40-22:55 (about 15 min), playwright_proxy (CATALOG_PROXY_N=2), 1 tab, 5 s gap. Blocks: 0 (6/6 HTTP 200, 0 redirects; `06_run/output/capture.log`).

| stage | check.md |
|---|---|
| 01_scope | pass (origin https://iaq.na.panasonic.com) |
| 02_discover | pass 6 urls (4 REF stated + 2 sitemap.xml for REF rows with no URL) |
| 03_survey | pass flagged: sample 6; routes hand-written |
| 04_playbook | pass flagged: learned 6; no unseen pages exist |
| 05_check_12 | pass flagged: 6/6, values 9/9 ok |
| 06_run | pass 6/6 |

- REF rows: 8 (6 unique pages; 3 Swidget rows share one page).
- Outcomes: found 6, page_only 2, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 4, description 4, install guide 6, certificate 0 (image 8/8).
- page_only: WhisperFresh Select MERV 13 / MERV 8 filters: title + model only; Resources = IAQ catalog only.
- Intelli-Balance filters: filter install guide only; the submittal sheet on the page is for the parent ERV FV-10VE1 (left out).
- Swidget rows 7838466/7838470/7838467: sku holds spec labels, not part numbers; page model S16001WA. Filled, flagged.
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps (skill-gaps.md):
1. G2: 3 REF rows are spec labels stored as SKUs (one Swidget product).
2. G1: 4/8 REF rows had no product_url; matched by name in sitemap.xml.
3. G3: contracts assume >= 25 sample / 12 unseen; scope here is 6 URLs.

## sample gap2 run (fixed proxy)

2026-12-12, 17:05-18:05 (about 60 min), playwright_proxy (CATALOG_PROXY_N=3), 1 tab, 10 s gap. Lead plus splits s1, s2, s4, s5. Blocks: 0, captchas: 0.

| Stage | Check |
|---|---|
| 01_scope | pass, reused (origin https://iaq.na.panasonic.com) |
| 02_discover | `gap2-check.md`: pass, 139 URLs to capture plus 9 url_note pages; 19/19 url_note rows resolved via sitemap.xml (13 exact SKU, 6 by name) |
| 03_survey | reused |
| 04_playbook | `gap2-check.md`: pass flagged. Route widened to /hvac/ and /erv/; HVAC spec_sheet and install_guide routes added |
| 05_check_12 | `gap2-check.md`: pass, 12/12 unseen (6 /hvac/, 6 /erv/), 0 unmatched |
| 06_run | `gap2-check.md`: pass, 149/149 pages replayed, 0 unmatched |

- REF rows: 163, all `gap = no_spec_sheet`; 19 url_note rows.
- Outcomes: found 147, page_only 14, not_found 2, unavailable 0.
- Filled: spec sheet 112, install guide 132 (rows flagged no_install_guide), certificate 0. Description: 0 (no row needed one). Image: recorded for all 161 live rows.
- not_found: D-65Black and D-65White. The stated URL `destratification-fans` redirects to the category listing and is not in sitemap.xml.
- page_only: 5 backdraft dampers (BDD-4 to 12), duct adapter, AVR-5, ADAT-2.5, FV-SW20VEC1, and 5 HVAC controllers. These 5 have only Brochures, Manuals or Replacement Parts; 2 of them have an install manual, but those rows already had one.
- url_note rows:
  - BalancedHome (8): the stored names say "MERV 13 filter", but the SKUs are ERV units. Matched to /erv/<sku> pages, each printing its own model and submittal.
  - Contractor packs (5): the page model line "A + B" contains the SKU exactly.
  - Flagged (6): 5 Swidget spec labels → on-off-switch (S16001WA), and LT45 → lint-trap-lt4s (page prints LT4S, likely a typo).
- Rows per capture source: lead 44, s1 27, s2 28, s4 27, s5 27, first gap-run cache 8.
- Capture: many status-0 loads (over 60 s) and about 5 head-only shells across the lead and splits. Fixed by waiting for the server's first response (`commit`) plus 90 s for the title, and dropping shells before import. Log: `06_run/output/gap2-capture.log`.
- Output: `06_run/output/gap2-results.csv` (163 rows, with `gap` column), `gap2-summary.json`, join `gap2-capture/merge.py`.

Top 3 gaps (skill-gaps.md):
1. G7: 8 REF rows have the wrong stored name (filter name on ERV unit SKUs).
2. G8: proxy page loads over 60 s, and head-only shells imported as 200s unless filtered.
3. G10/G4: no engine command joins replay output to REF rows; one-off read-only merge.
