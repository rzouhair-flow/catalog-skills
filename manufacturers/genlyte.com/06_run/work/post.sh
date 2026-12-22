#!/bin/sh
# post.sh: import dump, append its __log to family-captured.tsv, refresh todo-now.txt
R=.; w=$R/manufacturers/genlyte.com/06_run; o=$w/output
D=.playwright-mcp/genlyte-dump.json
python3 - "$D" "$o" <<'PY' || exit 3
import json,sys,re
d=json.load(open(sys.argv[1])); d=json.loads(d) if isinstance(d,str) else d
log=d.pop('__log','')
if 'BLOCK' in log:
    open(sys.argv[2]+'/capture.log','a').write('BLOCK '+log+'\n'); print('BLOCK'); sys.exit(1)
json.dump(d,open(sys.argv[1],'w'))
open(sys.argv[2]+'/family-captured.tsv','a').write(log+'\n' if log else '')
rows=[l.split('\t') for l in log.splitlines()]
import time
open(sys.argv[2]+'/capture.log','a').write(time.strftime('%F %T')+f" batch {len(rows)} families, tabs 1, gap 5s, codes {sum(int(r[2]) for r in rows if r[0]=='200')}, views {sum(int(r[3]) for r in rows)}, short {sum(1 for r in rows if r[0]=='200' and int(r[2])<int(r[1]))}, blocks 0\n")
PY
cd $R && uv run python _tools/import_browser_pages.py $D | tr '\n' ' ' && rm -f $D
cut -f5 $o/family-captured.tsv | sort -u > /tmp/gdone.txt
grep -vxFf /tmp/gdone.txt $o/family-urls-06.txt > $w/work/todo-now.txt; echo "left $(wc -l < $w/work/todo-now.txt | tr -d ' ')"
