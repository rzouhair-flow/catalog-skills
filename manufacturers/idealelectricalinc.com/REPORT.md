# Report: idealelectricalinc.com

Filled from the stage outputs only; every number names the file it came from.

| Stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass |
| 03_survey | pass |
| 04_playbook | pass |
| 05_check_12 | pass |
| 06_run | not run |
| 07_links | not run |
| 08_verify | not run |
| 09_etim | not run |

- **Hosts and brands:** `https://idealelectricalinc.com` (IDEAL Electrical; WordPress VIP + WooCommerce + Aprimo CDN; bot tier `open`; non-US WPML locales, merch Shopify store, and sibling corporate hosts out of scope) — from `01_scope/output/scope.md`.
- **Playbook check (05_check_12):** 12/12 pages matched (`exit=0`, `html_only=true`, 0 unmatched, 0 missing instructions) — `sku` 12/12, `name` 12/12, `description` 12/12, `category` 12/12, `image` 12/12, `specs` 12/12, `spec_sheet` 3/12, `catalog` 2/12, `installation` 1/12, `sds` 1/12, `children` 3/12 (`05_check_12/output/report.json`); value check 16/16 `ok` (`05_check_12/output/values.md`).
- **Not published (stopped early per rule 3.11):** `etim` (0/30 survey + 0/12 held-out + 0/3 Playwright), `manual` (covered by `installation`), `drawing_cad`, `certificate`, `lifecycle` (discontinued items appear only via `/product-category/discontinued/` breadcrumb).
- **Bulk replay (06–09):** not run during sample gap-fill discovery; deterministic workers run bulk replay over `runs/sample-gaps-2026-12-20/01_gaps/scrape-urls/idealelectricalinc.com.txt` (1,511 URLs; 1,807 rows in `gap-urls/idealelectricalinc.com.csv`) using `04_playbook/output/idealelectricalinc.com.json` on rung 1 plain HTTP (`--html-only --delay 2`).
- **Blockers and gaps:** none blocking; 4 survey/engine heuristics fixed in recipe/playbook and logged as G1–G4 in [skill-gaps.md](skill-gaps.md).
- **Next step:** Run deterministic rung-1 bulk replay over the sample gap list using `manufacturers/idealelectricalinc.com/04_playbook/output/idealelectricalinc.com.json`.
