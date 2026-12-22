"""Workspace status: every manufacturer folder, its stages, results and live captures, from disk.

usage: uv run python -I _tools/status.py [--quiet]
writes: manufacturers/STATUS.md (tracked table), runs/status.json and runs/status.html (dashboard).
Reads only files (check.md, *-results.csv, <job>-capture/**/res-*.json and progress.txt) plus
`hc ls --json` for live agents. Progress formats: rules 5.9. Safe to run any time; triggers:
git post-commit hook, the browser-fleet watcher, a 15-min timer while a fleet runs.
"""

import csv
import glob
import html
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGES = ["01_scope", "02_discover", "03_survey", "04_playbook", "05_check_12", "06_run"]
FOUND = {"found", "new_sheet", "verified"}
csv.field_size_limit(10**9)


def read_lines(path):
    try:
        with open(path, errors="replace") as fh:
            return [x.strip() for x in fh if x.strip()]
    except OSError:
        return []


def first_line(path):
    try:
        with open(path) as fh:
            return fh.readline().strip()
    except OSError:
        return ""


def results(path):
    """Outcome counts of one results CSV (rules 5.9 columns; older files: whatever has 'outcome')."""
    counts, rows = Counter(), 0
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            rows += 1
            counts[(row.get("outcome") or "").strip() or "-"] += 1
    return rows, counts


def captured(cap_dir):
    refs = set()
    for path in glob.glob(os.path.join(cap_dir, "**", "res-*.json"), recursive=True):
        try:
            with open(path) as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            data = data.get("results", data.get("records", []))
        for rec in data if isinstance(data, list) else []:
            if isinstance(rec, dict) and rec.get("st") is not None:
                refs.add(rec.get("ref"))
    return len(refs)


def progress(cap_dir):
    """Last batch line per browser folder: time, s/page, gap, blocks."""
    out = []
    for path in sorted(glob.glob(os.path.join(cap_dir, "**", "progress.txt"), recursive=True)):
        lines = read_lines(path)
        batch = [x for x in lines if "s_per_page" in x or "done=" in x]
        last = batch[-1] if batch else (lines[-1] if lines else "")

        def num(key, line=last):
            m = re.search(key + r"=([\d.]+)", line)
            return m.group(1) if m else None

        out.append(
            {
                "browser": os.path.relpath(os.path.dirname(path), cap_dir) or "lead",
                "time": last.split(" ")[0] if last else "",
                "s_per_page": num("s_per_page"),
                "gap_ms": num("gap_ms"),
                "blocks": int(num("blocks") or 0) + sum("BLOCKED" in x for x in lines),
            }
        )
    return out


def live_agents():
    try:
        raw = subprocess.run(
            ["hc", "ls", "--json"], capture_output=True, text=True, timeout=20
        ).stdout
        return [
            t
            for t in json.loads(raw).get("terminals", [])
            if t.get("agent", "").startswith("claude") and t.get("name")
        ]
    except (OSError, ValueError, subprocess.SubprocessError):
        return []


def last_commit(folder):
    try:
        return subprocess.run(
            ["git", "log", "-1", "--format=%cs %h", "--", folder],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=20,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def host_status(folder):
    host = os.path.basename(folder)
    stages = {s: first_line(os.path.join(folder, s, "output", "check.md")) for s in STAGES}
    passed = sum(v.startswith("pass") for v in stages.values())
    failed = [s for s, v in stages.items() if v.startswith("fail")]
    res = []
    for path in sorted(glob.glob(os.path.join(folder, "06_run", "output", "*results.csv"))):
        rows, counts = results(path)
        res.append(
            {
                "file": os.path.basename(path),
                "rows": rows,
                "found": sum(v for k, v in counts.items() if k in FOUND),
                "outcomes": dict(counts),
            }
        )
    caps = []
    for cap in sorted(glob.glob(os.path.join(folder, "06_run", "output", "*-capture"))):
        job = os.path.basename(cap)[: -len("-capture")]
        ref = os.path.join(folder, "02_discover", "output", f"{job}-ref-urls.txt")
        total = len(read_lines(ref)) if os.path.exists(ref) else None
        caps.append(
            {"job": job, "captured": captured(cap), "total": total, "browsers": progress(cap)}
        )
    return {
        "host": host,
        "stages_passed": passed,
        "stages_failed": failed,
        "stages": stages,
        "results": res,
        "captures": caps,
        "last_commit": last_commit(folder),
    }


def state(h):
    if h.get("live"):
        return "running"
    if h["stages_failed"]:
        return "failed " + ",".join(h["stages_failed"])
    if h["results"]:
        return "done"
    return f"stages {h['stages_passed']}/6" if h["stages_passed"] else "recipe only"


def build():
    hosts = [
        host_status(f)
        for f in sorted(glob.glob(os.path.join(ROOT, "manufacturers", "*")))
        if os.path.isdir(f)
    ]
    agents = live_agents()
    for h in hosts:
        for c in h["captures"]:
            tot = c["total"] or 0
            files = glob.glob(
                os.path.join(
                    ROOT,
                    "manufacturers",
                    h["host"],
                    "06_run",
                    "output",
                    c["job"] + "-capture",
                    "**",
                    "progress.txt",
                ),
                recursive=True,
            )
            newest = max((os.path.getmtime(f) for f in files), default=0)
            if tot and c["captured"] < tot and datetime.now().timestamp() - newest < 3 * 3600:
                h["live"] = True
        h["state"] = state(h)
    return {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "agents": [{"name": a["name"], "status": a.get("status")} for a in agents],
        "hosts": hosts,
    }


def fmt(n):
    return f"{n:,}" if isinstance(n, int) else "-"


def table_rows(data):
    rows = []
    for h in data["hosts"]:
        res = h["results"][-1] if h["results"] else None
        cap = None
        if h["state"] == "running":
            cap = next(
                (c for c in h["captures"] if c["total"] and c["captured"] < c["total"]), None
            )
        if cap:
            pct = 100 * cap["captured"] // cap["total"]
            prog = f"{fmt(cap['captured'])} / {fmt(cap['total'])} pages ({pct}%)"
        elif res:
            prog = f"{fmt(res['rows'])} rows ({res['file']})"
        else:
            prog = "-"
        blocks = sum(b["blocks"] for c in h["captures"] for b in c["browsers"])
        rows.append(
            [
                h["host"],
                h["state"],
                f"{h['stages_passed']}/6",
                prog,
                fmt(res["found"]) if res else "-",
                str(blocks),
                h["last_commit"],
            ]
        )
    order = {"running": 0}
    rows.sort(key=lambda r: (order.get(r[1], 1), r[0]))
    return rows


HEAD = ["Host", "State", "Stages", "Progress", "Found", "Blocks", "Last commit"]


def write_md(data, rows):
    lines = [
        "# Manufacturer status (generated by `_tools/status.py`; do not edit)",
        "",
        f"Generated {data['generated']}. {len(rows)} folders. Live agents: "
        f"{len(data['agents'])}. Dashboard: `runs/status.html`.",
        "",
        "| " + " | ".join(HEAD) + " |",
        "|" + "---|" * len(HEAD),
    ]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    with open(os.path.join(ROOT, "manufacturers", "STATUS.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


def write_html(data, rows):
    live = (
        "".join(
            f"<li>{html.escape(a['name'])} <span>{html.escape(str(a['status']))}</span></li>"
            for a in data["agents"]
        )
        or "<li>none</li>"
    )
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows
    )
    caps = ""
    for h in data["hosts"]:
        for c in h["captures"]:
            if c["total"] and c["captured"] < c["total"]:
                for b in c["browsers"]:
                    caps += (
                        f"<tr><td>{html.escape(h['host'])}</td><td>{html.escape(b['browser'])}</td>"
                        f"<td>{b['s_per_page'] or '-'}</td><td>{b['gap_ms'] or '-'}</td>"
                        f"<td>{b['blocks']}</td><td>{html.escape(b['time'])}</td></tr>"
                    )
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta http-equiv="refresh" content="60">
<title>Catalog status</title><style>
body{{font:14px system-ui,sans-serif;margin:24px;color:#1b1b1f}}h1{{font-size:20px}}
table{{border-collapse:collapse;margin:12px 0 24px}}td,th{{border-bottom:1px solid #ddd;padding:4px 10px;text-align:left}}
th{{background:#f4f4f6}}span{{color:#777}}</style></head><body>
<h1>Catalog status</h1><p>Generated {data["generated"]} (page reloads every 60 s; data refreshes on
each commit, fleet event and every 15 min while a fleet runs).</p>
<h2>Live agents</h2><ul>{live}</ul>
<h2>Live browsers</h2><table><tr><th>Host</th><th>Browser</th><th>s/page</th><th>Gap ms</th><th>Blocks</th>
<th>Last batch</th></tr>{caps}</table>
<h2>Manufacturers</h2><table><tr>{"".join(f"<th>{x}</th>" for x in HEAD)}</tr>{body}</table></body></html>"""
    with open(os.path.join(ROOT, "runs", "status.html"), "w") as fh:
        fh.write(page)


def main():
    data = build()
    rows = table_rows(data)
    os.makedirs(os.path.join(ROOT, "runs"), exist_ok=True)
    with open(os.path.join(ROOT, "runs", "status.json"), "w") as fh:
        json.dump(data, fh, indent=1)
    write_md(data, rows)
    write_html(data, rows)
    if "--quiet" not in sys.argv:
        print(
            f"{len(rows)} hosts, {sum(r[1] == 'running' for r in rows)} running -> manufacturers/STATUS.md, "
            "runs/status.html"
        )


if __name__ == "__main__":
    main()
