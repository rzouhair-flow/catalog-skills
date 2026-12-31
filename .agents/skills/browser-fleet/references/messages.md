# Coordinator messages (send with `hc send <agent> "<text>"`)

Each message states the decision, the exact files, and how to finish. End with "Do not stop to ask."

| Event | Message gist |
|---|---|
| Pace change (rule 3.1) | "Use the explicit operator gap, otherwise zero. Honor 429 and Retry-After." |
| Hand-off | To the busy agent: "Split your REMAINING uncaptured lines: keep the first half, write the second half to `../<free>/todo-b.txt`, never load those yourself. Reply `HANDOFF <n> -> <file>`, then continue your half." To the free agent: "Capture the lines in `todo-b.txt`; result files `res-b<NNN>.json`; do not merge. Finish `DONE <name>-b: <c>/<n>`." |
| Merge | To the lead: "Range <k> finished (<c>/<n>, <blocks>) in `<folder>/`. When your own range is done, merge ALL of `<JOB>-capture/` including it, then report DONE with totals." |
| Recovery | "Checkpoint the affected item. Apply rules 3.3 and 5.2, verify the repair and resume eligible work. Never reassign a refusal. Report unresolved dependencies and resume conditions." |
| Nudge | Only after the agent's last line shows it stopped (not a batch timer): "Continue: <exact next step>." |
| Resume after Retry-After | "Resume the eligible queue on its original routes. Apply the requested settings. Report active workers and pending items." |
