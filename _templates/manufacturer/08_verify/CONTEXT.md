# 08_verify - check stored rows against the site

One job: field-by-field findings for stored rows, with every correcting rule spot-checked.

## Inputs
- Working (this run): `<M>/01_scope/output/rows.csv`
- Reference (every run): field statuses only, `jq '.fields | map_values(.status)' <M>/03_survey/output/<host>.json` (what the site publishes = the checklist)
- Working (this run): `<M>/00_worth/output/source-map.csv`
- Reference (every run): `.agents/skills/catalog-verify/references/verdicts.md`
- Reference (every run): `_shared/rules.md` (sections 1 and 5)

Do NOT load: fetched pages in bulk, the playbook's values (the check must not repeat the extractor's mistakes).

## Process
1. `uv run python _tools/gate.py <M>/08_verify`; on failure repair the prerequisite and rerun the gate (rule 5.2).
2. No `rows.csv`, or only its header: write `pass skipped: no stored rows` and copy 07's `coverage.csv` to `output/`.
3. `uv run python -m catalog_skills.verify --input <M>/01_scope/output/rows.csv --out-dir <M>/08_verify/output --sample 400 --seed 7 > <M>/08_verify/output/stdout.json`
   (pages come from the 07 cache; add `--fetch` only for rows 07 did not reach).
4. Read `quality.json` only. For each correcting rule (`corrected` / `conflict` verdicts) open 5
   random findings and write `output/spot-check.md`: rule, 5 rows, right/wrong.
5. A rule wrong on 2 or more of 5: mark it `untrusted` in `spot-check.md`, add a skill-gaps
   row; its corrections are not handed over. Never edit rows by hand.

## Outputs
- `findings.csv`, `corrections.csv`, `review.csv`, `documents.csv`, `quality.json`, `spot-check.md`, `coverage.csv` -> `output/`

## Check
Write `output/check.md`: `pass <n> rows` if `quality.json` covers the input rows (or the
sample) and `spot-check.md` has 5 rows for every correcting rule; else `fail: <why>`.
Line 2 lists untrusted rules, if any.
`coverage.csv` (written by 07) lists every `source-map.csv` field with products filled, products total and the reason
for each gap. A field below its mapped coverage with no reason: `fail: coverage <field>`.
