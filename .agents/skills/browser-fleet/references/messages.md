# Coordinator messages (send with `hc send <agent> "<text>"`)

Each message states the decision, the exact files, and how to finish. End with "Do not stop to ask."

| Event | Message gist |
|---|---|
| Pace change (rule 3.1) | "From your NEXT batch set the browser gap to <ms>. Tabs as earned up to 6. Back-off automatic: timeout/429 -> 5000 then 10000, step down after 50 clean loads. Block -> stop, reply BLOCK. After 100 loads write `PACE-TEST <gap>: <loads>, <timeouts>, <429s>, s_per_page=<x>`." |
| Hand-off | To the busy agent: "Split your REMAINING uncaptured lines: keep the first half, write the second half to `../<free>/todo-b.txt`, never load those yourself. Reply `HANDOFF <n> -> <file>`, then continue your half." To the free agent: "Capture the lines in `todo-b.txt`; result files `res-b<NNN>.json`; do not merge. Finish `DONE <name>-b: <c>/<n>`." |
| Merge | To the lead: "Range <k> finished (<c>/<n>, <blocks>) in `<folder>/`. When your own range is done, merge ALL of `<JOB>-capture/` including it, then report DONE with totals." |
| Recovery | "Checkpoint the affected item. Apply rules 3.3 and 5.2, verify the repair and resume eligible work. Never reassign a refusal. Report unresolved dependencies and resume conditions." |
| Nudge | Only after the agent's last line shows it stopped (not a batch timer): "Continue: <exact next step>." |
| Re-spawn after wait (rule 3.12) | Prompt for retry-proxy.sh: "You are SPLIT <p> of HOST <h>, PROXY <p>, re-spawned after a <reason> wait. Load ONE test page from your todo first: any block sign -> reply `BLOCK ...` and stop. Clean -> reply `RETRY OK`, wait for a hand-off file, then capture it at 1 tab, gap +0.5 s, earning tabs." Then tell the busiest agent to hand off half its remaining lines to `split-<p>/todo-r.txt`. |
