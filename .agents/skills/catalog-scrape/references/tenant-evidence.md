# Resolve catalog gaps with tenant evidence

Inspect the exact manufacturer page first. Check visible ordering tables,
variant selectors, public catalog responses, and linked original PDFs. Record
the page URL, exact field or control, what it proves, and why it falls short.
If you find a reusable pattern, check it on a second product before scaling.
Keep a small sanitized public fixture and record the parser selector and
identity checks. Keep tenant records in the authorized run workspace.

For an unresolved configuration, read the authorized tenant's
manufacturer-facing PO, factory quote, or acknowledgment lines. Start with a
tenant-scoped export. If a live read tool is available, use permissions that
enforce tenant scope and return only the fields below. A tenant argument is
input validation. The service or database must enforce access independently.
If access is missing, record that and request a tenant-scoped export.

## Match a scoped JSON Lines export

```sh
python -m catalog_skills.recovery tenant-orders --tenant-id "$TENANT_ID" \
  --candidates configurations.jsonl --export tenant-lines.jsonl > tenant-matches.json
```

Each candidate needs `source_key`, `manufacturer`, `model`, and a nonempty
`options` object of string values. Each export line needs `tenant_id`,
`line_id`, `manufacturer`, `model`, `options`,
`manufacturer_part_number`, and `source_type` (`manufacturer_po`,
`factory_quote`, or `factory_acknowledgment`). Use consistent manufacturer
and option labels. Record market, voltage, finish, and optional accessories
when they distinguish variants. Include explicit absences as selections when
the source confirms them. Resolve incomplete or ambiguous configurations in
the review queue before passing them to this command.

The matcher compares the entire configuration. It retains the exact part
number and opaque line reference, holds conflicting codes, and rejects an
export containing a different tenant. Preserve any contradictory evidence.
Do not use tenant order lines to infer unobserved option combinations.

## Attach the outcome to every requested row

Include the source key, status, evidence references when available, and next
action when unresolved. For public evidence retain URL and the table, control,
or page locator. For tenant evidence retain tenant ID, line ID, and source type.
In shared reports use only references the audience is authorized to see.

| Outcome | Next action |
| --- | --- |
| Code matched to an exact configuration | Verify product ownership, spec sheet, and image before import. |
| Family with missing selections | Save the options and request the missing selections. |
| No exact tenant match | Retry the manufacturer configurator or request a factory quote. |
| Conflicting code or identity | Review the competing sources and edition or variant scope. |
| Source or tenant access unavailable | Request an authorized export or try a permitted manufacturer source. |
