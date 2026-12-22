---
name: etim-sheets
description: >-
  Claim, extract, validate, and submit Catalog ETIM spec-sheet PDF units
  (`sheets` or `sheet`) with strict verbatim quote and numeric-in-quote checks.
  Use when reading manufacturer spec sheets to populate ETIM feature values.
---

# ETIM sheets

Extract ETIM feature values from stored manufacturer spec sheets with zero
hallucination. Every single extracted value must carry a verbatim quote from
that sheet's `text`.

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every unit of the request is processed or carries a written reason; outputs named in this skill's Report exist; checks in the procedure passed.

## Procedure

When a model is needed, report the choice from the
[quality and cost policy](../catalog-scrape/references/model-selection.md)
for `etim-sheets`. Extract native PDF text before asking a model to interpret it.

1. Claim the next `sheets` unit and hydrate cached class features/instructions:
   ```sh
   uv run python .agents/skills/etim-sheets/scripts/claim.py \
     --worker etim-skills-1 --run-dir runs/etim-session
   ```
2. Read the hydrated file printed in `unit_path`.
3. For each sheet in `sheets` (keyed by `document_id`), read ONLY that sheet's
   own `text` and `parts`:
   - Fill `sheet_check` (`matches` | `general` | `wrong`) with verbatim `evidence`.
   - Put family-wide facts in `common` and SKU-specific facts in `parts`.
   - Never name a `rider` part in `parts`.
   - Copy `quote` **verbatim** from that sheet's `text`.
   - For type `N`/`R`, the exact `number` (and `number_max` for `R`) MUST appear
     in `quote`, with `unit` as written on the sheet.
   - For type `A`, use only legal `EV` codes; for type `L`, use boolean `true`/`false`.
   - Never carry values between sheets and never invent values absent from the text.
4. Save JSON to `runs/.../units/<id>-proposal.json`.
5. Validate locally and submit (use `--dry-run --release-on-dry-run` for testing):
   ```sh
   uv run python .agents/skills/etim-sheets/scripts/validate_and_submit.py \
     --unit-file runs/etim-session/units/<id>-hydrated.json \
     --proposal-file runs/etim-session/units/<id>-proposal.json \
     --run-dir runs/etim-session --worker etim-skills-1
   ```
   - Exit code `2` reports missing verbatim quotes, numbers absent from quotes,
     or bad EV codes. Fix or drop offending entries and re-run once.
