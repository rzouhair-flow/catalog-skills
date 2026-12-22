# Open a trusted data pack in about 2 minutes

1. Type “Check my example-lighting.com data pack offline before I use it.”
2. Answer “Which file?” with “The pack dated 2026-12-22 from my catalog lead.”
3. Answer “Where should I unpack it?” with “A new empty folder called review.”
4. Check that every file matches its fingerprint in `SHA256SUMS`. Stop on any mismatch.
5. Open `deliverables/SUMMARY.md`.

## Files unpacked into review

```text
review/
├── README.md
├── SHA256SUMS
└── deliverables/
    ├── SUMMARY.md
    └── etim-classes/2026-12-22-classes.csv
```

## Sample SUMMARY.md

```md
# Review the example-lighting.com class
1. Open etim-classes/2026-12-22-classes.csv.
2. Compare product 101 with its original description.
3. Keep the file local until approved.

1 proposed class. 0 changes sent.
```

## Sample check on the fictional pack

```text
deliverables/SUMMARY.md: OK
deliverables/etim-classes/2026-12-22-classes.csv: OK
README.md: OK
```

A match means the files agree with the enclosed list. Confirm the sender separately.
