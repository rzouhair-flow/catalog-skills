# 01_snapshot - read field coverage per maker and per rep firm from the read-only database

One job: produce the 4 CSVs the dashboard reads. READ-ONLY (SELECT only).

## Inputs
- Reference: `BRIEF.md` and `BRIEF-showcase.md`.
- Previous snapshot, for the trend: the newest `deliverables/coverage/*-per-manufacturer.csv` (optional).

## Process
1. Use an approved read-only export for both briefs. Allow about 20 minutes.
2. Confirm the column contract below (headers exactly; extra columns are fine).

## Outputs (`output/`)
- `per-manufacturer.csv`: `catalog_id,name,domain,live_products,pct_<field>...`
- `per-firm-manufacturer.csv`: `firm,maker,match,catalog_ids,live_products,pct_<field>...` (catalog_ids space-separated)
- `per-firm.csv`: `firm,line_card_makers,in_catalog_distinct,live_products`
- `not-in-catalog.csv`: `firm,maker,domain,why`
- `<field>` = sku desc cat img spec spec_pdf install cert other_pdf etim_class etim_feat (0-100).
- `per-manufacturer-showcase.csv`: `catalog_id,products,with_image,with_spec,with_etim_class,with_etim_features,spec_sheets_stored,images_stored,pdf_pages`
- `showcase-totals.json` (+ `check-showcase.md`): the unscoped showcase counters
- `REPORT.md`, `queries.sql`

## Check
`check.md` `pass` when the sum of `live_products` in `per-manufacturer.csv` equals
the approved active product count run at the same time (within 0.5%).
