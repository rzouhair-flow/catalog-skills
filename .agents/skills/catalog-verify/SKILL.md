---
name: catalog-verify
description: >-
  Check stored catalog data for correctness against the manufacturer's own
  product page, field by field (SKU, name, category, image, lifecycle,
  placeholders), and propose evidenced corrections. Zero model calls per row.
  Use for "is this data right", "check / vet / audit the catalog data", data
  quality at scale, or alongside spec-resolve in the same run.
---

# Catalog verify (stored data -> findings + evidenced corrections)

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every input row has findings; 5 samples per correcting rule spot-checked; `corrections.csv`, `review.csv`, `documents.csv`, `quality.json` written; families built with `--catalog` when an export exists.

## The thing to understand first

**Coverage is not correctness.** A row can have a SKU, a name and a spec sheet and
still be wrong: nVent "SKUs" that are photo file names, Hubbell page ids instead of
catalog numbers, names that are the code, items the maker discontinued. This skill
checks each stored field against what the manufacturer's page states, and keeps the
evidence. It never writes to Catalog: corrections are a CSV for Codex (or a
staging endpoint, on request).

## Procedure

1. **Get the rows.** A CSV export, from Codex (read-only export) or a file the user gives.
   Columns: `product_id, manufacturer, sku, product_name, product_url`; optional
   `manufacturer_id, category, image_url`. A field is checked only if its column exists.
2. **Run it.** Pages come from the shared `spec-resolve` cache, so after a
   `spec-resolve` run this costs no requests:
   ```sh
   uv run python -m catalog_skills.verify --input export.csv --out-dir runs/<job>/quality \
     [--fetch] [--browser-fallback] [--sample 400 --seed 7]
   ```
   * `--fetch`: fetch pages not yet cached (robots.txt + per-host delay).
   * `--sample N`: N random rows per manufacturer (seeded, reproducible). 400 rows
     give a field accuracy within about ±5%. Sweep a manufacturer in full only when
     its sample falls below the bar.
   * Family rows whose parts list is built by JavaScript: run
     `family_explode --render` first (see `spec-resolve`).
3. **Read `quality.json` only**: verdicts and rules overall, then per manufacturer
   per field. Do not read the pages.
4. **Spot-check before handing over**: 5 random findings per correcting rule
   (`corrected`/`conflict`). A rule that misfires gets fixed in `verify.py` with a
   regression test, never patched row by row.
5. **Hand over** `corrections.csv` (evidenced, apply-ready) and `review.csv`
   (conflicts for a person or a decision packet).

## Report

Rows checked, findings by verdict, top rules, and per-manufacturer field accuracy
(`confirmed / (confirmed + corrected + conflict)`), plus what was spot-checked and
any rule fixed. Name the files: `findings.csv`, `corrections.csv`, `review.csv`,
`documents.csv`, `quality.json`.

## References (load only the one you need)

- [verdicts.md](references/verdicts.md): verdicts, rules, spec-sheet ladder, document types, the survey as checklist.
- [source-routes.md](references/source-routes.md): where else a product's data and documents live.
- [families.md](references/families.md): `family_explode` + `parent_child`, plan actions, configurator rule.
