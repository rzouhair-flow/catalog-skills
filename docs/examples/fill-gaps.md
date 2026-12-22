# Check two missing descriptions in about 2 minutes

1. Type “Fill Example Firm’s missing descriptions for example-lighting.com using saved product links. Stop at packaging.”
2. Answer “Which manufacturers?” with “Only Example Lighting on the firm’s list.”
3. Answer “What limits?” with “10 pages, 1 browser, no proxies, 3,000 tokens, $0, stop at 16:00 UTC today.”
4. Check the product codes against the agent’s evidence.

## Key files the agent writes

```text
runs/example-firm-gaps-2026-12-22/
├── 05_audit/example-lighting.com.md
└── 06_package/output/check.md
deliverables/gap-fill/
├── CARD.md
└── 2026-12-22-ready-to-send/held-values/
    ├── values.csv
    ├── manifest.csv
    └── batches/descriptions.json
```

## Sample 06_package rows in values.csv

All 10 fictional products lack descriptions. Only 2 pages show a description beside the exact product code. Hold the other 8. The tier labels the evidence used for each value.

```csv
tier,product_id,field,value
exact,101,description,Beam 1 wall light
exact,102,description,Beam 2 wall light
```

## Sample check.md

```text
pass 10 pages audited, 2 descriptions packaged locally, 8 held, 0 overwrites, 0 sent
```

Compare the two rows with the [offline batch](dry-run.md).
