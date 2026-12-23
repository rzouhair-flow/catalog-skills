# Model selection by task and cost

**Site workers: the model and effort that discovery tested for that site come first (rule 4.6).** The roles below are
for work with no site test: design, coordination, scanned pages. Names are examples of a tier (strong, mid, cheapest):
use the same tier of whichever agent is available.

**Roles: Opus designs, Sonnet runs, Haiku reads, code decides.**

| Role | Model | Does | Never |
|---|---|---|---|
| Design / debug | Opus | new rules, root causes, reviews of a failing pilot | poll, summarise logs, read rows in bulk |
| Run the job | Sonnet (main session for long runs: `/model sonnet`) | start runs, read summaries, dispatch subagents, report | redesign mid-run without saying so |
| Read / sort | Haiku subagents | transcribe pages, triage review queues, first-pass ETIM chunks | decide a verified count |
| Decide | code (matcher, validators) | every accepted value | — |

## The ladder (every model task)

1. **Code first.** Deterministic tools take every item they can (resolver, verify, OCR text).
2. **Cheapest suitable model** (Haiku) on what is left, as proposals only.
3. **Code checks** every proposal (same strict matcher/validators). Accepted = passed.
4. **Escalate once** only rejected-but-plausible or `?`-marked items, to Sonnet. Never Opus for rows.
5. **Abstain** when the source lacks the evidence.

## Pilot gate: earn the right to scale

Before more than 50 items (pages, rows, clusters): run a pilot of about 20, then
```sh
uv run python -m catalog_skills.model_choice --pilot runs/<job>/pilot.json
# {"task","model","items","accepted","tokens"}: tokens = the subagents' reported usage
```
`go` needs yield >= 25% AND <= 30,000 tokens per accepted result. Re-run the gate on the
CUMULATIVE numbers after every batch, not only after the pilot: a lucky pilot happens. `stop`: change the
approach (better source, crop, other reader), do not just run more. Report the numbers.

## Measure cost per ACCEPTED result

A cheap model that rarely finds anything is expensive. Score and choose by cost per
accepted result; `choose_model` ranks by it whenever fixtures report `accepted`.
Measured so far:

| Task | Model | Per item | Yield | Per accepted | Status |
|---|---|---|---|---|---|
| `page-transcribe` (scanned TE drawings), pilot | Haiku | 12.1k tokens/page (10 per subagent) | 9 of 24 parts | ~26.9k tokens | gate: go |
| `page-transcribe`, all 100 pages | Haiku | 8.4-9.5k tokens/page (20 per subagent) | 18 of 163 parts (11%) | ~54k tokens | **gate: stop**. The pilot was luckier than the rest; most scanned TE drawings print no spec row for the part. Next: a better source (TE product data sheets), not more reading |

## Pack the subagent's bag

Each subagent pays a fixed setup cost before its first item. So: 20-25 items per
subagent (not 10), at most 4 at once, a brief under 200 words, outputs written to files
(never pasted back into the main session). Measure per-item tokens per batch size and
record it in the table above. Not built yet: cropping pages to the title block and tables
(needs layout detection; add when per-page cost is the blocker).

## Re-test the choice when

a new model ships, a new document type appears, or a batch spot-check fails.

Discovery, fetch, parsing, OCR, receipt checks, and example import checks use local
tools first. Use a model only to resolve evidence those tools cannot decide or
for ETIM interpretation. Select a model for that task before sending a batch.

```sh
uv run python -m catalog_skills.model_choice --task catalog-scrape
uv run python -m catalog_skills.model_choice --task catalog-recovery --report runs/reviewed-pilot.json
uv run python -m catalog_skills.model_choice --task etim-classify --report runs/model-eval.json
```

Add `--available-model <id>` for each model the current harness can use. Report
the selected model, measured pilot cost, fixture count, and exact agreement.
The selector is offline. It picks the lowest total measured cost from models
that pass every validator, score at least 90% exact agreement, and are within
five percentage points of the best valid measured agreement. These are pilot
thresholds. Use a representative sample before scaling beyond it.

## Evidence for the choice

- For ETIM, compare named models on the same recorded fixtures using
  `scripts/eval_skills_batch.py --models MODEL_A,MODEL_B --json-out runs/model-eval.json`.
  This makes paid calls. Use a previously measured report when available.
  The bundled fixtures are a smoke test. Confirm on the job's actual classes,
  feature values, and difficult cases before a large run.
- For catalog recovery, review up to ten of the same unresolved rows for each
  candidate, with examples of wrong-model PDFs, missing order codes, and
  ambiguous variants. Score exact code, PDF ownership, title/image, and
  abstention against independently checked source evidence. Mark a unit
  invalid if any unsupported value was promoted. Keep the same fixture IDs
  and reference answers for every model. Include every call's actual cost.
- A reviewed catalog pilot uses a JSON array. Each entry has `model`,
  `mode: "reviewed-pilot"` and `details`. Each detail has `skill:
  "catalog-recovery"`, `fixture`, `valid`, `agreement` (0–1) and `cost_usd`.
  Keep source-linked review evidence with that report. Use equivalent task
  names for audit or recon pilots.
- An offline mock, a run mixing primary and escalation models, or a run with
  missing billing data cannot select a winner. If the result is
  `unbenchmarked`, use the lowest-cost suitable model already available for a
  bounded pilot and label that choice provisional. Keep unresolved records
  held when the evidence is insufficient.

## Keep the run bounded

Send only unresolved excerpts with their product, document, and page IDs.
Deduplicate excerpts by file hash and page. For recovery, use at most ten
records in a batch, aiming for 1,500 input and 600 output tokens. Compare every
accepted value with its source. Escalate only the failed or ambiguous records,
once, when better interpretation could resolve a real ambiguity. Abstain if
the source lacks the required evidence. Report the initial and escalation
model, accepted results, input/output tokens, and known actual cost separately.
