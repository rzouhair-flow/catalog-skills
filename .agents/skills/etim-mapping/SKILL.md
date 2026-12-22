---
name: etim-mapping
description: >-
  Claim, map, validate, and submit Catalog ETIM spec-key mapping units
  (manufacturer spec keys onto ETIM features and EV value codes). Use when
  mapping structured manufacturer product specs to ETIM features.
---

# ETIM mapping

Map one `(manufacturer, ETIM class)` spec-key unit at a time. One decision
applies to hundreds or thousands of products, so skip uncertain keys rather
than guessing.

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every unit of the request is processed or carries a written reason; outputs named in this skill's Report exist; checks in the procedure passed.

## Procedure

When a model is needed, report the choice from the
[quality and cost policy](../catalog-scrape/references/model-selection.md)
for `etim-mapping`.

1. Claim the next mapping unit and hydrate cached class features/instructions:
   ```sh
   uv run python .agents/skills/etim-mapping/scripts/claim.py \
     --worker etim-skills-1 --run-dir runs/etim-session
   ```
2. Read the hydrated file printed in `unit_path`.
3. For each key in `keys`, write one decision in `{"decisions": [...]}`:
   - Copy `source_key` **character-for-character** from `keys[].source_key`.
   - Pick an `EF` code from `features`, or `null` if no ETIM feature clearly fits.
   - Do not map two keys to the same `feature_id` in one unit; pick the better key.
   - Only map when `confidence >= 0.8`. Below `0.8`, use `"feature_id": null`.
   - For numeric/range features (`N`/`R`) of length, mass, temperature, volume,
     pressure, or area, set `unit_in` to the written manufacturer unit (never guess).
   - For coded features (`A`), populate `values` with legal `EV` codes (or `null`).
   - Always include a one-sentence `rationale`.
4. Save JSON to `runs/.../units/<id>-proposal.json`.
5. Validate locally and submit (use `--dry-run --release-on-dry-run` for testing):
   ```sh
   uv run python .agents/skills/etim-mapping/scripts/validate_and_submit.py \
     --unit-file runs/etim-session/units/<id>-hydrated.json \
     --proposal-file runs/etim-session/units/<id>-proposal.json \
     --run-dir runs/etim-session --worker etim-skills-1
   ```
   - Exit code `2` lists exact local validation or HTTP 422 errors. Fix ONLY the
     failed keys (at most once) and re-run.
