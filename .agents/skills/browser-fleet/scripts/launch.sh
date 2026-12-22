#!/bin/bash
# Launch one fleet agent: one Claude in hc, one visible browser on one proxy.
# usage: RUN=runs/<job> JOB=<tag> launch.sh <agent-name> <proxy-N> "<prompt>"
# Run from the repo root. Stagger calls about 60 s (sleep between them) so a host never sees a burst.
set -euo pipefail
: "${RUN:?set RUN=runs/<job>}" "${JOB:?set JOB=<tag>}"
name=$1; proxy=$2; prompt=$3
cfg="$RUN/mcp/proxy-$proxy.json"
[ -f "$cfg" ] || { echo "missing $cfg (copy scripts/mcp-proxy.json.tmpl)"; exit 1; }
hc run --bg --name "$name" --cwd "$PWD" --no-parent --label "run=$JOB" -- \
  claude --permission-mode auto --name "$name" --mcp-config "$cfg" --strict-mcp-config "$prompt" >/dev/null
echo "started $name on proxy $proxy"
