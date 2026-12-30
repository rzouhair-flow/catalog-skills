#!/bin/sh
# Resumable, chunked playbook replay (links only). Frozen: do not edit while a run uses it.
#   sh _tools/run_chunks.sh manufacturers/<slug> <host>
# Reads  manufacturers/<slug>/02_discover/output/product-urls.txt
#        manufacturers/<slug>/04_playbook/output/<host>.json
# Writes manufacturers/<slug>/06_run/output/chunks/c###   (50 URLs each)
#        manufacturers/<slug>/06_run/output/c###.json (+ .agent-tasks.jsonl, .families.csv, .log)
# A finished chunk is skipped on re-run. Stops at the first chunk that exits non-zero
# (exit 2 = engine stopped: 403/challenge cool-down hold). Delay: DELAY env, default 2 s.
set -u
ws=$1; host=$2; out=$ws/06_run/output
urls=$ws/02_discover/output/product-urls.txt
.venv/bin/python _tools/gate.py "$ws/06_run" || exit 1
target=$(.venv/bin/python _tools/host_capacity.py "$ws") || exit 1
if [ "${CATALOG_DOMAIN_LIMIT:-$target}" != "$target" ]; then
  echo "Browser target changed. Recheck 00_worth capacity.json for $target workers."
  exit 1
fi
export CATALOG_DOMAIN_LIMIT="$target"
pb=$ws/04_playbook/output/$host.json
recipe=$ws/03_survey/output/$host.json
.venv/bin/python _tools/method_grade.py check "$recipe" || exit 1
[ -s "$urls" ] || { echo "missing or empty: $urls"; exit 1; }
[ -f "$pb" ] || { echo "missing: $pb"; exit 1; }
mkdir -p "$out/chunks"
[ -n "$(ls "$out/chunks")" ] || split -l 50 -a 3 "$urls" "$out/chunks/c"
n=0
for c in "$out"/chunks/c*; do
  n=$((n+1))
  o=$out/$(basename "$c").json
  [ -f "$o" ] && continue
  echo "chunk $(basename "$c")"
  .venv/bin/python _tools/method_grade.py chunk "$recipe" "$c" "$o" "$n" "$pb" > "$o.log" 2>&1 || {
    echo "STOP see $o.log"
    .venv/bin/python _tools/product_fields.py audit "$ws"
    exit 1
  }
done
.venv/bin/python _tools/product_fields.py audit "$ws"
