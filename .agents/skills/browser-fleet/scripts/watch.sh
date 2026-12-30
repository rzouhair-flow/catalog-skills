#!/bin/bash
# Exit when a fleet agent (name starts with $JOB- or full-) is idle and its last line is an event:
# DONE, BLOCK, READY, WAITING, a question, a stop or a failure. Run in the background; restart after each event.
# usage: JOB=<tag> watch.sh      (acks kept in ${ACK:-/tmp/fleet-$JOB-acked.txt})
: "${JOB:?set JOB=<tag>}"; ACK=${ACK:-/tmp/fleet-$JOB-acked.txt}; touch "$ACK"; last_status=0
while true; do
  for n in $(hc ls --json 2>/dev/null | python3 -c "import json,sys,os
p=(os.environ['JOB']+'-','full-')
try:
  [print(t['name']) for t in json.load(sys.stdin)['terminals'] if (t.get('name') or '').startswith(p) and t.get('status')!='working']
except Exception: pass"); do
    last=$(hc read "$n" 2>/dev/null | grep '^●' | tail -1); [ -z "$last" ] && continue
    echo "$last" | grep -qE "DONE|BLOCK|READY|WAITING|HANDOFF|\?|stopp|fail" || continue
    sig="$n $(echo "$last" | cut -c1-60 | md5sum | cut -c1-8)"
    grep -qxF "$sig" "$ACK" && continue
    echo "$sig" >> "$ACK"; uv run python -I _tools/status.py --quiet >/dev/null 2>&1; echo "ATTN $n"; echo "$last" | cut -c1-160; free -g | sed -n 2p; exit 0
  done
  # dashboard refresh every 15 min while the fleet runs (rules 5.9)
  now=$(date +%s)
  if [ $((now - last_status)) -ge 900 ]; then
    uv run python -I _tools/status.py --quiet >/dev/null 2>&1
    hc ls --json | python3 -c '
import json, os, sys
prefix = os.environ["JOB"] + "-"
agents = [t for t in json.load(sys.stdin)["terminals"] if (t.get("name") or "").startswith(prefix)]
active = sum(t.get("status") == "working" for t in agents)
target = os.getenv("TARGET_RUNS", str(len(agents)))
browsers = os.getenv("TARGET_BROWSERS", "per-host")
print(f"{prefix} active runs={active}/{target} browser target={browsers}")
if active < int(target):
    print("ATTN check eligible work and restore missing runs")
' || echo "ATTN fleet counts unavailable"
    last_status=$now
  fi
  sleep 45
done
