# ETIM gaps

From repository root set `RUN=runs/etim-$(date -u +%Y%m%d-%H%M%S)`, then
`mkdir -p runs && cp -R _templates/etim-run "$RUN"`. Follow [resource rules](../../_shared/rules.md).
For each stage set S to its copied path and run `python3 _tools/gate.py "$S" && mkdir -p "$S/output"`.
Stop on nonzero. End each stage with output/check.md, first line `pass <counts>` or `fail: <reason>`.
Resume with `python3 _tools/gate.py --status "$RUN"`. Invalidate downstream checks after input changes.

1. [Scope](01_scope/CONTEXT.md) from a dated export.
2. [Bake-off](02_bakeoff/CONTEXT.md) on known answers.
3. [Run](03_run/CONTEXT.md) by maker and chunk.
4. [Review](04_review/CONTEXT.md) votes and evidence.
5. [Package](05_package/CONTEXT.md) offline. Stop before sending.
