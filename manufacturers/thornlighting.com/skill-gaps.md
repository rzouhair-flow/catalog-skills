# Skill gaps: thornlighting.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| # | Stage | Issue | Fix here | Proposed for the pack |
|---|---|---|---|---|
| G1 | 06 | browser_run_code_unsafe echoes the whole batch script (URLs included) on every call: ~8k tokens per 60-page batch | lead: local helper served batch-NNN.js and took PUT of the dump (3-9 batches per call); splits: function stored once in the browser, URL slices per call | add a batch runner to `_tools/browser-capture.md` that loads batches by name and writes dumps without echoing them |
| G2 | 06 | hand-offs arriving while chained batches run cause repeat loads (46 lines loaded by split-3 and lead) | merged on URL key (update 2) | runner checks a `stop-at` file between batches, so a hand-off cuts the range before the next batch |
