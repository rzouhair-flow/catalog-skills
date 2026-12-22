# Find the first unfinished step in 1 minute

1. Type “Where did we stop on example-lighting.com? Read local files only.”
2. If asked “Which job?”, answer “The manufacturer folder.”
3. Read the first line without a pass.

## Existing files

Status writes nothing. Here are two checks from a fictional job.

```text
manufacturers/example-lighting.com/
├── 00_worth/output/check.md
└── 01_scope/output/check.md
```

## Sample reply

```text
00_worth: pass 30 products checked
01_scope: fail: missing page limit
02_discover: not run
```

The first line of `01_scope/output/check.md` explains the stop.

```text
fail: missing page limit
```

Give the agent a page limit before resuming, for example “At most 40 pages.”
