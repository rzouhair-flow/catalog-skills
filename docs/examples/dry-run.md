# Check an approved batch offline in about 1 minute

1. Type “Check the example-lighting.com descriptions locally. Prepare a dry run only.” A dry run checks files without sending them.
2. Answer “Which folder?” with “Use the [gap example](fill-gaps.md) dated 2026-12-22.”
3. Answer “Is this exact file list approved for review?” with “Yes, for offline review only.” If approval is missing, stop.
4. Compare the reported counts with the two approved rows.

## Sample inputs beside values.csv

The `sha1` column in `manifest.csv` records a file fingerprint. The example includes the final line break in the batch.

```csv
tier,route,file,n,sha1
exact,field-fill,descriptions.json,2,ca0e786c516b8914f2c0d3c8b566508fcdf0dd77
```

`batches/descriptions.json` holds both fictional descriptions.

```json
{"values":[{"product_id":101,"field":"description","value":"Beam 1 wall light"},{"product_id":102,"field":"description","value":"Beam 2 wall light"}]}
```

## File the agent writes

```text
runs/ingest-2026-12-22-160010.zip
├── README.md
├── SHA256SUMS
└── deliverables/
    ├── SUMMARY.md
    └── gap-fill/2026-12-22-ready-to-send/held-values/
        ├── manifest.csv
        └── batches/descriptions.json
```

## Sample reply

```text
Dry run 1 batches 2 items
runs/ingest-2026-12-22-160010.zip
```

Keep the ZIP local. Any send requires separate approval and a fresh check that both descriptions are still blank.
