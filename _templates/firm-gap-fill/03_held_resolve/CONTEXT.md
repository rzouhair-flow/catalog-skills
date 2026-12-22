# 03_held_resolve · shared links
Read held rows, product IDs, exact SKUs and discovery verdicts. Group by printed URL.
In visible MCP inspect the technical table for each exact SKU. Follow only its printed product link or use its own row. Record product_id,sku,field,value,source_url,row_evidence in output/resolved.csv for unambiguous row-specific values. Keep conflicts, blocked pages, family descriptions, unverified common specs/images, ambiguous links and generated sheets in output/held.csv with reasons. Stage new links for fresh worth assessment. Never release by name.

## Check
If none, write `pass no shared links`. Each input accounted for once. Verify each released field against its SKU and evidence. Write output/check.md with `pass` or `fail: reason`. Send nothing.
