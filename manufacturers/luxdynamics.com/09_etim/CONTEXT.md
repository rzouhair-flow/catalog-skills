# 09_etim - an ETIM class for every scraped product, cheapest evidence first

One job: an ETIM class per product from 06's replay, with tier, confidence and evidence; the
model only sees what rules and groups could not settle, once per group. Offline: no catalog writes.
Gate: needs only 06_run (07/08 may be skipped), so "ETIM for a scraped manufacturer" starts here.

## Inputs
- Working (this run): `<M>/06_run/output/c*.json`
- Reference (every run): `_shared/etim-rules/*.json` (regex rules on name / description / url), `_shared/etim-taxonomy.json`

Do NOT load: the taxonomy file itself (the command shortlists 5 classes per item), PDFs or your catalog API.

## Process
1. `uv run python _tools/gate.py <M>/09_etim`; non-zero exit: stop.
2. Tiers 1-2 (no model): `uv run python -m catalog_skills.etim_local --workspace <M>` -> `classes.csv`, `needs-model.jsonl`, `summary.json`.
3. Tier 3 (model, batched): read `needs-model.jsonl` 25 lines at a time. Each line is one group
   (or one ungrouped product): `key`, `members`, 3 sample `names`, 5 `candidates`. Pick one
   candidate class or none (`class_id` empty: accessory, part, not a product, or no candidate fits).
   Write `output/model-decisions.csv` with columns `key,class_id,confidence,rationale`
   (confidence 0.6-0.9; below 0.6 leave class_id empty). Never pick a class outside the 5 candidates.
4. `uv run python -m catalog_skills.etim_local --workspace <M> --merge` (rejects unknown classes).
5. Spot-check: 5 random products per tier (rule, group, model) and 5 for the 3 largest classes:
   open the product's 06 record (name, overview), write `output/spot-check.md` (product, class, right/wrong).
   A tier or class wrong on 2+ of 5: mark it `untrusted` there and add a skill-gaps row; a wrong
   rule is fixed in `_shared/etim-rules/` (rule 5.2), then rerun steps 2-4.
6. A pattern the model kept deciding (same class for many groups with one trade word) becomes a new
   rule in `_shared/etim-rules/` (log it): the next manufacturer then needs fewer model calls.

## Outputs
- `classes.csv` (url, name, group, class_id, class, tier, confidence, evidence, rationale), `summary.json`,
  `needs-model.jsonl`, `model-decisions.csv`, `spot-check.md` -> `output/`

## Check
Write `output/check.md`: `pass <n> products, <k>% without model` when every product has a tier other
than `model` without a decision, and `spot-check.md` has 5 rows per tier; else `fail: <why>`.
Line 2: untrusted tiers or classes, if any. Use `etim-classify` separately for the catalog hand-off.
