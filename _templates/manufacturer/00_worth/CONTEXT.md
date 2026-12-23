# 00_worth · is a capture useful?

## Inputs
Request, official host, missing fields, existing holdings, [run rules](../../../_shared/rules.md).
Run `uv run python _tools/gate.py <M>/00_worth`. Before sampling, check resource limits,
robots.txt (terms are quoted, never a stop: rule 3.7), consult catalog-check-existing and cap discovery. No bulk work yet.

## Process
1. Use existing evidence first. Follow printed product links in visible Playwright MCP across families and page types. Sample 30–50 distinct products or the available population within cap. Verify absences in hydrated tabs. Do not activate download buttons.
2. Write output/fields.csv with field,found,sampled,verdict,evidence_url for every requested field. Use provides (≥80%), sometimes (other positive count), never (0 of ≥30 relevant pages), click_only (generated), shared_link (multiple SKUs). Hold inconclusive zeros for review.
3. Write output/worth.md per host with field counts and verdicts, affected distinct products by field, projected unique pages, rung, time and tokens (sample seconds and tokens/page × pages, plus discovery overhead), cost basis and recommendation (pursue, pursue named fields only, skip).
4. Complete [worth-questions.md](worth-questions.md) in output. Recheck pre-run answers before replay.

## Check
Write output/check.md starting with `pass` only for a funded, bounded pursuit with evidence and both forms. Otherwise `fail: skip or reason`. Record defaults and skipped fields in worth.md.
