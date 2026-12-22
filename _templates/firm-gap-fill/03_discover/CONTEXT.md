# 03_discover · decide per host
Read 01 gap URLs and 02 bakeoff after both checks pass. Apply [00_worth](../../../_templates/manufacturer/00_worth/CONTEXT.md) to each host's gap sample only, replacing output/ with 03_discover/<host>/. Use its [questions](../../../_templates/manufacturer/00_worth/worth-questions.md).
Check holdings before sampling. Deduplicate by product and missing field across firms.
Route shared links to [resolution](../03_held_resolve/CONTEXT.md).

## Check
Write each host's check.md per 00_worth. List skips and holds in REPORT.md.
Write output/check.md with `pass` when every host has a recorded outcome and only passing hosts are queued. Otherwise `fail: reason`.
