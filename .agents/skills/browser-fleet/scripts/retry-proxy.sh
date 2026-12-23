#!/bin/bash
# Rule 3.12 (D17): log a dropped proxy, wait out its retry period, then re-spawn the same proxy's browser.
# usage: RUN=runs/<job> JOB=<tag> retry-proxy.sh <host> <proxy-N> <reason> "<Retry-After value or ''>" <agent-name> "<prompt>"
#   reason: 429 | 503 | timeout | 403 | captcha | blockpage
# Run in the background from the repo root; it prints RESPAWNED when the browser starts.
set -euo pipefail
: "${RUN:?}" "${JOB:?}"
host=$1; proxy=$2; reason=$3; ra=$4; name=$5; prompt=$6
now=$(date -u +%s)
if [[ "$reason" =~ ^(429|503)$ && -n "$ra" ]]; then
  if [[ "$ra" =~ ^[0-9]+$ ]]; then wait=$ra; else wait=$(( $(date -u -d "$ra" +%s) - now )); fi
  [ "$wait" -lt 60 ] && wait=60
elif [[ "$reason" =~ ^(429|503|timeout)$ ]]; then wait=2700
else wait=21600; fi
retry_at=$(date -u -d "@$((now + wait))" +%Y-%m-%dT%H:%M:%SZ)
printf '%s %s %s %s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$host" "$proxy" "$reason" "$retry_at" >> "$RUN/dropped.tsv"
echo "proxy $proxy on $host dropped ($reason); retry at $retry_at (wait ${wait}s)"
sleep "$wait"
HOST="$host" "$(dirname "$0")/launch.sh" "$name" "$proxy" "$prompt"
echo "RESPAWNED $name on proxy $proxy for $host at $(date -u +%H:%M)"
