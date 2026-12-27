# 09_etim - an ETIM class for every scraped product, cheapest evidence first

One job: an ETIM class per product from 06's replay, with tier, confidence and evidence; the
model only sees what rules and groups could not settle, once per group. Offline: no Catalog writes.
Gate: needs only 06_run (07/08 may be skipped), so "ETIM for a scraped manufacturer" starts here.

## Inputs
- Working (this run): `<M>/06_run/output/c*.json`
- Reference (every run): `_shared/etim-rules/*.json` (regex rules on name / description / url), `_shared/etim-taxonomy.json`

Do NOT load: the taxonomy file itself (the command shortlists the candidates per item), PDFs, Catalog.

## Process
1. `uv run python _tools/gate.py <M>/09_etim`; on failure repair the prerequisite and rerun the gate (rule 5.2).
2. Tiers 1-2 (no model): `uv run python -m catalog_skills.etim_local --workspace <M>` -> `classes.csv`, `needs-model.jsonl`, `summary.json`.
3. Tier 3 (model, by consensus, rule D19): each `needs-model.jsonl` line is one group, product line or
   product: `key`, `members`, 3 sample `names`, and its candidates (10 ranked classes + the core lighting
   classes). Decide them with 2-3 different models voting blind:
   1. `uv run python -m catalog_skills.etim_consensus ballot --out <M>/09_etim/output` (add `--redo-none`
      on a re-run: keeps classes already decided) -> `consensus/ballot.jsonl`.
   2. Two voters, each a different model, each alone with [voter.md](voter.md): Gemini 4 Neon (`agy`)
      writes `consensus/votes-gemini.csv`, Claude Sonnet writes `consensus/votes-claude.csv`.
   3. `uv run python -m catalog_skills.etim_consensus tally --out <M>/09_etim/output --voters gemini,claude`.
   4. `consensus/disputes.jsonl` not empty: a third voter, Codex (GPT), votes on it alone (voter.md) into
      `consensus/votes-codex.csv`; then `tally --voters gemini,claude,codex`. Tally writes
      `model-decisions.csv` (2 agree, or 2 of 3; else no class) and the agreement rate.
   One model alone (no second CLI): it writes `model-decisions.csv` from the ballot by voter.md, and
   check.md line 2 says `single model`.
4. `uv run python -m catalog_skills.etim_local --workspace <M> --merge` (rejects unknown classes).
5. Spot-check: 5 random products per tier (rule, group, model) and 5 for the 3 largest classes:
   open the product's 06 record (name, overview), write `output/spot-check.md` (product, class, right/wrong).
   A tier or class wrong on 2+ of 5: mark it `untrusted` there and add a skill-gaps row; a wrong
   rule is fixed in `_shared/etim-rules/` (rule 5.2), then rerun steps 2-4.
6. A pattern the model kept deciding (same class for many groups with one trade word) becomes a new
   rule in `_shared/etim-rules/` (log it): the next manufacturer then needs fewer model calls.

## Outputs
- `classes.csv` (url, name, group, class_id, class, tier, confidence, evidence, rationale), `summary.json`,
  `needs-model.jsonl`, `model-decisions.csv`, `consensus/` (ballot, votes, tally, disputes), `spot-check.md` -> `output/`

## Check
Write `output/check.md`: `pass <n> products, <k>% without model` when every product has a tier other
than `model` without a decision, and `spot-check.md` has 5 rows per tier; else `fail: <why>`.
Line 2: untrusted tiers or classes, if any, and `consensus <agreement>% (<voters>)` from `consensus/tally-*.json`. Hand-off to Catalog is the `etim-classify` skill, not this stage.
