#!/bin/sh
# fgap deterministic replay worker: one host, one exit, no agent. Links only; engine command only.
# usage: sh worker.sh <host> <playbook.json> <urls-file> <exit 0-5> <html|tabs> <outdir> [delay_s] [tabs]
# exit 0 = direct; 1-5 = keyring catalog-proxy-N (never printed). Legacy mode and tabs arguments cannot override locked fields.
# Writes <outdir>/e<exit>/c###.json per 50 URLs; skips finished chunks; stops at the first non-zero chunk (block / cool-down).
set -u
host=$1; pb=$2; urls=$3; ex=$4; out=$6; delay=${7:-2}
recipe=manufacturers/$host/03_survey/output/$host.json
.venv/bin/python _tools/method_grade.py check "$recipe" || exit 1
d=$out/e$ex; mkdir -p "$d/chunks"
[ -n "$(ls "$d/chunks")" ] || split -l 50 -a 3 "$urls" "$d/chunks"/c
case "$ex" in
  0) ;;
  [1-5]) if command -v secret-tool >/dev/null; then p=$(secret-tool lookup service "catalog-proxy-$ex") || exit 1
    else p=$(security find-generic-password -s "catalog-proxy-$ex" -w) || exit 1; fi  # macOS: start through hc, ssh cannot open the Keychain
    [ -n "$p" ] || exit 1
    export HTTPS_PROXY="$p" HTTP_PROXY="$p" CATALOG_HTTP_PROXY="$p";;
  *) exit 1;;
esac
n=0
for c in "$d/chunks"/c*; do
  n=$((n+1))
  o=$d/$(basename $c).json; [ -f "$o" ] && continue
  t0=$(date +%s)
  DELAY="$delay" .venv/bin/python _tools/method_grade.py chunk "$recipe" "$c" "$o" "$n" "$pb" > "$o.log" 2>&1
  rc=$?
  if [ $rc != 0 ]; then [ -f "$o" ] && mv "$o" "$o.stopped"; echo "$(date -u +%FT%TZ) $host e$ex BLOCK/STOP chunk $(basename $c) exit $rc" >> "$d/progress.txt"; exit $rc; fi
  echo "$(date -u +%FT%TZ) $host e$ex chunk $(basename $c) ok $(( $(date +%s)-t0 ))s" >> "$d/progress.txt"
done
echo "$(date -u +%FT%TZ) $host e$ex DONE $(ls $d/c*.json 2>/dev/null | wc -l)/$(ls "$d/chunks" | wc -l)" >> "$d/progress.txt"
