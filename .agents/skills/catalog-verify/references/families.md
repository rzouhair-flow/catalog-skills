# Catalog verify: families, parent/child

a configurator pattern for one page that hides many orderable parts.

## Families: parent/child (a configurator pattern)

A family row (one page, many orderable parts) becomes a parent with children, in the
shape the catalog uses for configurations:
`part_number = pn_separator.join([pn_stem] + option codes in group order)`.

```sh
uv run python -m catalog_skills.family_explode --input rows.csv --out parts.csv [--render]
uv run python -m catalog_skills.parent_child --parts parts.csv --input rows.csv \
  --catalog <maker>-all.csv --out-dir runs/<job>/families
```

`--catalog` is the manufacturer's FULL export from Catalog (the source of truth:
`product_id, sku, factory_part_number`). Without it, `create` only means "not in the rows
I was given", never "missing from Catalog": say so when reporting.

* `families.jsonl`: per parent, `structure: configurator` (configurator, base_model with
  `pn_stem` + shared specs + `base_product_id`, option_groups REQUIRED/OPTIONAL with
  coded options labelled by the spec that changes with them, selections) or
  `structure: enumerated` (plain parent -> children list).
* `plan.csv`: one line per unique child: `link` (exactly one existing row, no parent yet:
  set its `parent_id`), `already_linked`, `review_other_parent` (row already has a different
  parent), `review_many_parents` (several family pages list it; a row has ONE parent),
  `review_duplicates` (several rows share the code), or `create`. DB exports with a BOM are
  read as `utf-8-sig`.
* `children.csv`: parent_product_id -> child part number, option codes, child-only specs,
  part URL, and `existing_child_product_id` when the child is already a row.
* A configurator is emitted only if it rebuilds EVERY child exactly with the catalog's rule;
  otherwise the family stays enumerated. Never force a structure.
* A page with ONE part is not a family: `verify` corrects the row's SKU to that part.
* Ordering-guide tables in a PDF ("Series - Lumens - CCT - Voltage - Finish") list codes,
  not parts: that is a decision packet (read one page, write the configurator once as a
  rule), then the script checks every known part parses against it.
