# Bounded learning for catalog gaps

Use this when a required order code, product name, spec sheet, image, or
product identity remains unverified after the applicable deterministic checks.
Reuse prior captures and outcomes. Try applicable low-cost sources first, such
as structured data, labeled tables, native PDF text, local OCR on the relevant
crop, or an authorized tenant export for an exact configuration. Record the
checks actually used.

## Run one focused pass

Group rows by the same missing field and page behavior. Investigate one
representative row per group. Inspect one promising public page, download
control, or PDF section using the evidence already collected when possible.
Allow at most five minutes per group, including verification. Check a second
product only to confirm a promising rule. If the available evidence offers no
actionable lead, skip the inspection and flag the affected rows.

If a small excerpt still needs interpretation, use at most one model call per
group. Follow the [model selection guidance](model-selection.md). Cap the input
at 1,500 tokens and the output at 600. Ask for the exact observed fragment, its
locator, and the product identity it supports. Apply the normal evidence
checks before accepting any value.

Stop after a verified recovery, when the time limit expires, or when the lead
yields no usable evidence. Preserve a verified recovery for the exact row.
Promote a reusable check to the skill only after it succeeds on a second
product and rejects a missing or mismatched example. Save the smallest public
fixture and the replay check. Keep site-specific selectors in the run record.

## Flag the export

Add one entry per unresolved required field to the product row's
`unresolved_fields` array. For a flat CSV, serialize that array as JSON in
the `unresolved_fields` column. Use an empty array for rows with no unresolved
fields. Preserve the existing product key and any verified fields.

```json
{
  "field": "order_code",
  "reason": "configuration_required",
  "evidence_refs": ["manufacturer product URL, ordering options table"],
  "next_action": "Request the selected options and exact factory part number."
}
```

Use the reason that explains the stop, such as `source_unavailable`,
`identity_conflict`, `configuration_required`, `factory_quote_required`,
`missing_evidence`, or `learning_budget_exhausted`. Use an empty
`evidence_refs` array if no relevant source was available. Confirm the final
export contains the flag for every unresolved field and that those fields
receive no verified coverage credit.
