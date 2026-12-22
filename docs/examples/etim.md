# Review two product classifications in about 2 minutes

1. Type “Use the saved example-lighting.com export to fill missing ETIM classes and features. Include a features.jsonl review copy. Stop at review packaging.” ETIM gives product types and properties standard codes.
2. Answer “Which records?” with “Products 101 and 102 only.”
3. Answer “What evidence?” with “Use the exact model numbers and printed specifications. Hold disagreements.”
4. Compare both rows with the source after two independent models agree.

## Key files the agent writes

```text
runs/etim-20261222-120000/
├── 04_review/output/
│   ├── audit.csv
│   ├── features.jsonl
│   └── reviewed.jsonl
└── 05_package/output/
    ├── classes.csv
    ├── pending.csv
    ├── manifest.md
    └── check.md
```

## Sample classes.csv

Product 101 needs a class. All codes and numbers here are fictional.

```csv
product_id,etim_class_id,confidence
101,EC990001,0.98
```

## Sample features.jsonl

This optional review copy shows one model's evidence per line. Product 102 already has the matching class. Its sheet says “Dimmable: yes”. Keep features for 101 pending until its class is confirmed.

```jsonl
{"product_id":102,"maker":"example-lighting.com","model":"sample-a","source_run":"demo","held":false,"features":[{"feature_id":"EF990002","raw":"Dimmable: yes","boolean":true}]}
{"product_id":102,"maker":"example-lighting.com","model":"sample-b","source_run":"demo","held":false,"features":[{"feature_id":"EF990002","raw":"Dimmable: yes","boolean":true}]}
```

## Sample check.md

```text
pass 2/2 products reviewed, 1 class and 1 feature packaged, 1 feature pending, 0 sent
```
