# Freeze missing fields
## Inputs
Dated live product export, sent ledgers, local sheets and permission to process data.
## Process
1. Exclude delisted products. Group by product_id, hold conflicting SKUs or classes. Keep missing classes and absent feature keys only. Preserve existing classes.
2. Save maker, ID, SKU, name, description, category, family, URL, specs, existing class, feature keys, missing fields and sheet text reference in output/scope.csv. Never join shared URLs alone.
3. Sort by maker and numeric ID. Save input digest, per-maker totals and excluded IDs with reasons in output/manifest.md. Reserve known answers separately.
## Check
Write output/check.md. Pass only if unique input IDs equal queued plus excluded, no overlap and every queued ID has a gap and evidence.
