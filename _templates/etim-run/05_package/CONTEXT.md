# Prepare fill-only payloads
## Inputs
Passing review, holds and refreshed read-only export.
## Process
1. Remove holds, delisted IDs and newly filled keys. Write output/classes.csv with product_id,etim_class_id,confidence for class-fill (≤5,000 rows per batch).
2. Require matching live class for features. Defer dependencies to output/pending.csv until class confirmation. Group by model for spec-extract-values JSON files shaped `{"model":"…","answers":[{"product_id":1,"features":[{"feature_id":"EF000001","raw":"…","boolean":true}]}]}`. Use only supported typed values. Strip audit metadata.
3. Record counts, model provenance, hashes and exclusions in output/manifest.md. Mark CARDs built after copying dated reviewed files. No network writes.
## Check
Reopen batches and write output/check.md. Pass only with exact reconciliation to review, unique product/field keys and zero holds or overwrites. Stop. Sending requires separate explicit approval and fresh fill-only check.
