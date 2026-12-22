#!/bin/sh
# usage: next.sh N  -> writes batch.js with next N uncaptured family URLs
w=./manufacturers/genlyte.com/06_run; o=$w/output
touch $o/family-captured.tsv
cut -f5 $o/family-captured.tsv | sed 's/ .*//' | sort > /tmp/gdone.txt
grep -vxFf /tmp/gdone.txt $o/family-urls-06.txt | head -${1:-10} > /tmp/gnext.txt
n=$(wc -l < /tmp/gnext.txt | tr -d ' '); echo "todo-left $(grep -cvxFf /tmp/gdone.txt $o/family-urls-06.txt) batch $n"
python3 - <<'PY'
import json
u=[l.strip() for l in open('/tmp/gnext.txt') if l.strip()]
t=open('./manufacturers/genlyte.com/06_run/work/batch.tpl.js').read()
open('.playwright-mcp/genlyte-batch.js','w').write(t.replace('__URLS__',json.dumps(u)))
PY
