# ETIM classify: chunks for cheaper subagents (harness only)

Step 4 of [SKILL.md](../SKILL.md) in Claude Code or another harness. The headless worker does not use this.

In a harness, choose and show the model using the
[quality and cost policy](../../catalog-scrape/references/model-selection.md).
Use an available lower-cost subagent that meets the quality threshold.
Split, run one subagent per chunk in parallel, then merge:
```sh
uv run python .agents/skills/etim-classify/scripts/chunks.py split \
  --unit-file <unit_path> --out-dir runs/session/units/chunks --size 20
```
Give each subagent: this step-4 rule list, `.agents/skills/etim-classify/references/scope-guidance.md`, its
`chunk-N.json`, and the path `chunk-N-proposal.json` to write. Keep the
chunk's `cluster_id`s (1..k); merge maps them back, strips candidate text to the
bare `EC` code and abstains on invalid picks:
```sh
uv run python .agents/skills/etim-classify/scripts/chunks.py merge \
  --unit-file <unit_path> --out-dir runs/session/units/chunks \
  --out runs/session/units/<id>-proposal.json
```
Then review yourself only `review_low_confidence_cluster_ids` from the output.
