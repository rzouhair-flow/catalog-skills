# Report: <slug>

Filled from the stage outputs only; every number names the file it came from.

| Stage | check.md |
|---|---|
| 01-08 | paste `uv run python _tools/gate.py --status <M>` |

- **Hosts and brands:** from `01_scope/output/scope.md`.
- **Playbook check:** k/12 per field from `05_check_12/output/report.json`; value check from `values.md`.
- **Products found vs baseline:** replayed pages and matched variants from `06_run/output/`; baseline rows in `01_scope/output/rows.csv`.
- **Field coverage:** per field from `06_run/output/c###.json` reports.
- **Documents:** `07_links/output/summary.json` `documents_by_type`.
- **Findings:** `08_verify/output/quality.json`; untrusted rules from `spot-check.md`.
- **Blockers and gaps:** failed checks and [skill-gaps.md](skill-gaps.md) rows.
- **Next step:** one line.

There is no engine command yet that flattens the replay JSON into `products.csv` /
`documents.csv` / `families.csv`: hand over the chunk
JSONs, `.families.csv` and `.agent-tasks.jsonl` files instead of writing a converter.

## lighting run (fixed proxy) - stopped 07:07 (see BLOCKED section below)
- 2026-12-13 07:07 UTC STOPPED by coordinator (D9: Cloudflare challenged fixed proxy). Lead p2 saw 0 blocks (gap 2 s, tabs 4-6).
- 01-05 pass; 603 product URLs; captured 131/603 at stop (lead range 0-151: 51 left; split-1 152-301, split-4 302-602).
- Resume after the 45 min cool-down at 1 tab: `sh 06_run/output/lighting-capture/next.sh <NNN> 2500 1 152` (repo root, path under manufacturers/usailighting.com/).

## lighting - BLOCKED (partial), merged 2026-12-13 09:20 UTC
- Status: **BLOCKED** (D9, second Cloudflare challenge). No more pages opened after 09:06 UTC.
  - Challenge 1: about 07:04-07:10 UTC, fixed proxy, home page (`https://www.usailighting.com/`); 45 min cool-down to 07:55.
  - Challenge 2: 09:06 UTC, fixed proxy (split 3 resume, 1 tab, 3 s gap), 403 + challenge on
    `https://www.usailighting.com/1-25-inch-recessed-square-led-downlights-littleones-micro-m1sd-ho` (line 317).
- Captured: 331 of 603 list lines (lead p2: 131 before 07:07; split 3: 201 from 07:55 to 09:06, 4 timeouts, 0 x 404).
- **Uncaptured: 271 lines** (outcome `not_found`, listed in `lighting-summary.json` `missing`; first is line 316). 1 line unavailable (old alias slug redirects to an http:// challenge).
- Outputs (`06_run/output/`, via `lighting-capture/merge.py`): lighting-results.csv 603 URL keys; products.csv 331; models.csv 507 (list-page model rows); lighting-summary.json.
- Fields on the 331 products: sku/name/description/image 331, IES 329, install 327, catalog 315, spec sheet 259, cert (Declare label) 188.
- New 331, gaps filled 0 (TBD brand, no catalog REF rows). Variant pages: 47 SKUs on 141 URLs (e.g. B4SD under Molex/Platformatics/SmartEngine PoE), kept.
- dupcheck `usailighting.com`: 603 URL keys, repeated 0, shared with other hosts 0: GATE PASS.
- To finish: after a long cool-down (hours, not 45 min), 1 tab, gap 3 s or more, `SPLIT=<n> sh 06_run/output/lighting-capture/next.sh <NNN> 3000 1`, then rerun merge.py.
