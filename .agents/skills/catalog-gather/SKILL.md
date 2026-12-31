---
name: catalog-gather
description: >-
  Drive Catalog's free server-side catalog gather stages (`pdf_backfill`,
  `image_backfill`, `pdf_parse`, `embed`, `spec_capture`, `etim_apply`) with
  zero LLM polling tokens, and before/after
  acceptance-criteria delta reporting. Use for catalog backlog sweeps or
  checking manufacturer readiness.
---

# Catalog gather (zero-token deterministic)

Run free server-side catalog stages safely without spending LLM tokens on
polling or overloading the configured workers.

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every unit of the request is processed or carries a written reason; outputs named in this skill's Report exist; checks in the procedure passed.

## Procedure

1. Always dry-run first to inspect active runs, demand-ranked free stages, and
   any paid stages (`image_recapture`, Firecrawl scrapes) that will be skipped:
   ```sh
   uv run python .agents/skills/catalog-gather/scripts/run_gather.py \
     --run-dir runs/gather-session --dry-run
   ```
2. Launch approved free stages and wait for before/after `criteria[].verdict`
   deltas after concurrent launch.
   ```sh
   uv run python .agents/skills/catalog-gather/scripts/run_gather.py \
     --run-dir runs/gather-session --wait
   ```
   - Launch all approved free stages by default. Apply `--max-runs` or `--max-live-runs` only when requested.
   - Optional filters: `--slugs watts,sloan` or `--industry electrical`.
3. Report movement in numbers (`criteria[].pct` and `verdict` before vs after),
   plus anything skipped for being paid (`image_recapture`) or capped.
