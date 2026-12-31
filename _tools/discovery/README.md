# Resume discovery

From the repository root, use existing domain-named workspaces with an approved
`manufacturers/<domain>/00_worth/output/products.txt`. Stop other writers first.
Run `uv run python -m _tools.discovery example.org` offline. The first pass
backs up report files in `before-repair/`, rebuilds the deterministic sample
(10%, rounded up, maximum 200), checks pages and sheets, and updates the
checklist, field report and gaps. Review gaps before advancing. No automatic pass.

For approved live retries, complete setup, check terms. Install browser extras and pdftotext. Set
`CATALOG_HTTP_PROXY` only if setup enables proxies. Run
`uv run --extra browser python -m _tools.discovery --live example.org example.net`.
Each invocation runs one pass. Rerun at the reported next_utc (epoch seconds).
Overdue retries precede repairs. Transient errors wait 1 then 2 seconds before
manual review. Share HTTP 429 and Retry-After for the host. Record unavailable pages individually. Inspect `discovery-state.json` per
host for progress. Exit status reports command errors, never ingestion readiness.
