# 03_method_pick · one method for all needed fields

## Inputs
Require a passing 03_discover/<host>/check.md and completed pre-run.md. In that directory save sample.txt (12 unique HTTPS product URLs in fixed order, two difficult variants), fields.txt (approved space-separated image spec_sheet documents description specs, SKU always checked), and [extractors.json](../../../_tools/extractor-format.md) if no existing recipe. Use observed embedded JSON or published sitemap/API data only. Require hc, playwright-mcp, two voting CLIs and capacity for three browsers plus HTTP. Set CATALOG_HTTP_PROXY only for an approved fixed proxy.

## Process
1. Run `CATALOG_RUN="$RUN" uv run --extra browser python _tools/method_pick.py "$host"`. Parallel probes share the same 12 products. Rank embedded, HTTP, headless, proxy HTTP, proxy headless, visible Playwright MCP. Without approved proxy record both unavailable. Respect aggregate site limits or hold. Several isolated hosts may run within capacity.
2. [Visible readers](browser.md) Neon and Opus form the answer key, Sol breaks disagreements. Hold unresolved fields. Compare values including verified absences. Cheapest single rung with 12/12 for every needed field wins. MCP-only results require manual capture and review, never automatic replay.
3. Record elapsed time, bytes, shared resource estimates from grade.json plus CLI token spend and proxy charges per rung in costs.md. Stop on block. No proxy switching.

## Check
Require <host>/check.md pass, grade.md, models.md, answer-key.jsonl, costs.md and current method.lock.json before 04. Write output/check.md with `pass` for accounted hosts or `fail: reason`. Use `sh _tools/run_chunks.sh manufacturers/$host "$host"` only for passing hosts. Every 500 pages verify one against MCP. Stop and repeat on drift.
