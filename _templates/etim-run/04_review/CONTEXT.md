# Audit independently
## Inputs
Passing chunk ledger, both models’ rows, skips, source text and taxonomy.
## Process
1. Require two distinct models agreeing on product and class and, per feature, code, normalized value and unit. Exclude unsupported quotes, invalid codes and existing keys. Write output/holds.tsv with ID, field, reason and chunk including skips.
2. Within each maker split into blocks of 5,000. Sample 20 per block including the last (all if smaller). Record seed, IDs and semantic checks against exact SKU, class and raw feature evidence in output/audit.csv.
3. Any error holds affected family and prompts fresh review after repair. Write remaining approved rows to output/reviewed.jsonl with both voters and provenance.
## Check
Write output/check.md. Require reconciled counts, complete audit and zero unresolved sampled errors among releases. December Helium pilot 5/20 and run1 9/20 flagged. Opus 80 automated checks lack semantic review. Disjoint IDs give no agreement. Keep all historical candidates unsent.
