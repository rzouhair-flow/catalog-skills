# Decide which fields to pursue in about 10 minutes

1. Type “Is example-lighting.com worth checking for images and descriptions? Sample only.”
2. Answer “Which products?” with “The 40 products missing both fields.”
3. Answer “What limits?” with “30 sample pages, 40 total, 1 browser, 5,000 tokens, $0, stop by 15:00 UTC today.” Tokens measure the text an assistant processes.
4. Answer “Which fields should we keep?” with “Images only. Stop after this decision.”

## Files the agent writes

```text
manufacturers/example-lighting.com/00_worth/output/
├── fields.csv
├── worth.md
├── worth-questions.md
├── pre-run.md
└── check.md
```

## Sample fields.csv

These fictional links show where the agent found evidence. Leave them unopened.

```csv
field,found,sampled,verdict,evidence_url
image_url,27,30,provides,https://example-lighting.com/products/beam-1
description,0,30,never,https://example-lighting.com/products/beam-2
```

## Sample worth.md

```text
Pursue images only. 40 products lack each field.
Images appeared on 27/30 pages (provides). Skip descriptions, absent on 30/30 (never).
Use 1 visible browser, no proxy. Reuse the 30 samples. 10 pages remain.
40 pages × 12 seconds + 2 minutes of setup = 10 minutes total.
40 × 100 tokens + 500 setup tokens = 4,500 tokens within the existing allowance.
Extra cost $0. Stop by 15:00 UTC.
```

## Sample check.md

```text
pass 1 field selected, limits recorded, 0 bulk pages opened
```
