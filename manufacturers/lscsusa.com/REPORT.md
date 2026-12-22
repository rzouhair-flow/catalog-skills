# Manufacturer report: LS Cable & System USA (lscsusa.com)

- **Origin**: `https://lscsusa.com` (HubSpot CMS behind Cloudflare CDN; Busway at `https://lsbusway.com/` out of scope)
- **Bot tier**: `guarded` (Cloudflare CDN headers, 0 blocks/challenges on rung 1 plain HTTP and rung 2 `browser`)
- **Rung**: **Rung 1 (plain HTTP, `--html-only`)** — server-rendered static HTML; 0 blocks over 49 plain HTTP requests + 18 browser checks
- **Site type**: `pdf_first` (no per-SKU HTML product pages; single static directory `https://lscsusa.com/datasheets` holds 1,261 active PDF links across 18 sections + 10 commented-out Series E5 links)

## Stage status (gapfill discovery run 2026-12-20)

| Stage | Status | Notes |
|---|---|---|
| `01_scope` | pass | Confirmed `https://lscsusa.com`, `robots.txt` open on `/datasheets` and `/products/*`, no `Crawl-delay` |
| `02_discover` | pass | Supplied gap URLs (`sample.txt` 40 + `held-out-12.csv` 12 = 52; full gap list 676 URLs) |
| `03_survey` | pass flagged: sku not published | Rung 1 HTTP 200 on `/datasheets*`, HTTP 404 on `/resources/datasheets*`; recipe updated to `page_type: pdf_first` (G1) |
| `04_playbook` | pass | Proven playbook `04_playbook/output/lscsusa.com.json`; 4/4 clean on `learn-replay.json` |
| `05_check_12` | pass flagged: sku not published | `exit=0`; 6/6 live `/datasheets?spec=*` pass 100%; 6/12 moved `/resources/datasheets?spec=*` HTTP 404 (G3); `image`, `description`, `specs`, `etim` not published in HTML |
| `06_run`–`09_etim` | not run | Discovery-only run (`BRIEF-discover.md` step 6) |

## Key finding for bulk replay

- Fetch **`https://lscsusa.com/datasheets` ONCE** (plain HTTP, 1 GET request, 422 KB) instead of fetching 676 URLs: `?spec=` is ignored by the server and JS, and `/resources/datasheets?spec=*` (37 gap URLs) returns HTTP 404.
- Parse all `(anchor.text.strip(), anchor['href'])` pairs from `.section .description a[href*=".pdf"]` (1,261 active PDFs) and match each row's `?spec=` value or SKU (12/12 held-out and 39/40 active + 1/40 commented-out E5 sample URLs match 1:1).
- `image`, `description`, `specs`, and `etim` are **not published in HTML** on `/datasheets` (0/12). Closing those gaps requires parsing the linked PDF spec sheets or obtaining a maker data export from LS Cable & System USA.
