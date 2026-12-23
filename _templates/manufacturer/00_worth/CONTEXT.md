# 00_worth · is a capture useful?

## Inputs
Request, official host, missing fields, existing holdings, [run rules](../../../_shared/rules.md).
Run `uv run python _tools/gate.py <M>/00_worth`. Before sampling, check resource limits,
robots.txt (its closures and the terms are quoted, never a stop: rule 3.8), consult catalog-check-existing and cap discovery. No bulk work yet.

## Process
Copy [discovery-checklist.md](discovery-checklist.md) to output/ first and finish every item. Use its defaults instead of asking the user. The gate rejects `pass` while an item is open.
1. Use existing evidence first. Follow printed product links in visible Playwright MCP across families and page types. Sample 30–50 distinct products or the available population within cap. Verify absences in hydrated tabs. Do not activate download buttons.
2. Read the linked spec sheets for SKU, order code matrix and specs, and list every document type ([rules 2.5 and 2.6](../../../_shared/rules.md#2-links-only-files-opened-only-for-discovery-reading-or-proof)). Never report a field missing before this step.
3. Write output/fields.csv with field,source,found,sampled,verdict,evidence_url (source = page or pdf, one row each) for every requested field. Use provides (≥80%), sometimes (other positive count), never (0 of ≥30 relevant pages), click_only (generated), shared_link (multiple SKUs). Hold inconclusive zeros for review.
4. Write output/worth.md per host with field counts and verdicts, affected distinct products by field, projected unique pages, rung, time and tokens (sample seconds and tokens/page × pages, plus discovery overhead), cost basis and recommendation (pursue, pursue named fields only, skip).
5. Write output/source-map.csv with field,rank,source,where,how,coverage,traps,evidence_url ([rules 2.7](../../../_shared/rules.md#2-links-only-files-opened-only-for-discovery-reading-or-proof)) and the host's row in known-sites.md. Later stages apply it to every product.
6. Run the model test ([rule 4.6](../../../_shared/rules.md#4-spend-and-services)): `uv run python _tools/model_bench.py check|run|score <slug>`. It writes output/model-bench.md and puts `scrape_model` and `scrape_effort` in summary.json.
7. Complete [worth-questions.md](worth-questions.md) in output. Recheck pre-run answers before replay.

## Check
Write output/check.md starting with `pass` only for a funded, bounded pursuit with evidence and both forms. Otherwise `fail: skip or reason`. Record defaults and skipped fields in worth.md.
