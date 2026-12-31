# 00_worth · is a capture useful?

## Inputs
Request, official host, missing fields, existing holdings, [run rules](../../../_shared/rules.md).
Run `uv run python _tools/gate.py <M>/00_worth`. Before sampling, check resource limits,
robots.txt (terms are quoted, never a stop: rule 3.8), consult catalog-check-existing and cap discovery. No bulk work yet.

## Resume interrupted discovery

For domain-named workspaces using the [discovery runner](../../../_tools/discovery/README.md), stop other writers and run `uv run python -m _tools.discovery <domain>` from the project root. Review output/discovery-checklist.md and gaps.json. Retry approved work with `--live` when due. Check each repaired item against its evidence as you go. Rerun the gate before advancing.

## Process
Show F12 in each discovery plan. Record clean and warm Chrome 143 loads in Obscura, then the isolated CatalogSkills comparison on the same sampled product. Verify both before visible MCP. Stop on refusals.

Finish every item in the gate-created copy of [discovery-checklist.md](discovery-checklist.md). Complete F9–F12 under rules 3.2 and 3.7 and save capacity.json. Use its defaults instead of asking the user. The gate rejects `pass` while an item is open.
1. Use existing evidence first. Save the full filtered sitemap product inventory in output/products.txt, one URL per line. If unavailable, document the equivalent publisher inventory in worth.md. Run `python3 _tools/discovery_report.py sample <M>`. Inspect every URL in output/sample.txt under rules 3.2 and 3.7. The sample spans sorted unique URLs, 10% rounded up, maximum 200. Record uncovered families. Verify absences in hydrated tabs. Do not activate download buttons.
2. Read the linked spec sheets for SKU, order code matrix and specs, and list every document type ([rules 2.5 and 2.6](../../../_shared/rules.md#2-links-only-files-opened-only-for-discovery-reading-or-proof)). Never report a field missing before this step.
3. Run `python3 _tools/discovery_report.py init <M>` once from project root. Complete output/fields.csv with field,source,found,sampled,verdict,evidence_url,example,reason (source = page or pdf, one row each) for every requested field. Use provides (≥80%), sometimes (other positive count), never (0 in the completed sample, with reason), click_only (generated), shared_link (multiple SKUs). Page counts must cover the exact sample and cite a sampled page. Count relevant PDFs separately. Seek images and record gaps, accepting absent images. Hold inconclusive zeros for review. Follow the required product fields rule. Run `python3 _tools/discovery_report.py report <M>` after completing source-map.csv. Attach output/field-report.md to the discovery handoff and list partial, absent and open items explicitly in worth.md.
4. Write output/worth.md per host with field counts and verdicts, affected distinct products by field, projected unique pages, rung, time and tokens (sample seconds and tokens/page × pages, plus discovery overhead), cost basis and recommendation (pursue, pursue named fields only, skip).
5. Write output/source-map.csv with field,rank,source,where,how,coverage,traps,evidence_url ([rules 2.7](../../../_shared/rules.md#2-links-only-files-opened-only-for-discovery-reading-or-proof)) and the host's row in known-sites.md. Later stages apply it to every product.
6. Run the model test ([rule 4.6](../../../_shared/rules.md#4-spend-and-services)): `uv run python _tools/model_bench.py check|run|score <slug>`. It writes output/model-bench.md and puts `scrape_model` and `scrape_effort` in summary.json.
7. Complete [worth-questions.md](worth-questions.md) in output. Recheck pre-run answers before replay.

## Check
Write output/check.md starting with `pass` only for a funded, bounded pursuit with evidence and both forms. Otherwise `fail: skip or reason`. Record defaults and skipped fields in worth.md.
