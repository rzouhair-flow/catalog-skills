#!/bin/bash
# Launch one fleet agent: one hc terminal, one visible browser on one proxy, on the agent, model
# and effort that discovery chose for this host (rule 4.6), whichever agent that is. No tested model: it refuses to start.
# usage: RUN=runs/<job> JOB=<tag> HOST=<slug> launch.sh <agent-name> <proxy-N> "<prompt>"
# Run from the repo root. Stagger calls about 60 s (sleep between them) so a host never sees a burst.
set -euo pipefail
: "${RUN:?set RUN=runs/<job>}" "${JOB:?set JOB=<tag>}" "${HOST:?set HOST=<slug>, the manufacturers/ folder name}"
name=$1; proxy=$2; prompt=$3
cfg="$RUN/mcp/proxy-$proxy.json"
[ -f "$cfg" ] || { echo "missing $cfg (copy scripts/mcp-proxy.json.tmpl)"; exit 1; }
setting=$(python3 _tools/model_bench.py pick "$HOST" "$cfg")
args=(); while IFS= read -r a; do args+=("$a"); done <<< "$setting"
hc run --bg --name "$name" --cwd "$PWD" --no-parent --label "run=$JOB" -- \
  "${args[@]}" "$prompt" >/dev/null
echo "started $name on proxy $proxy: ${args[*]:0:7}"
