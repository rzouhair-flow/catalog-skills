import csv
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

if __package__:
    from . import method_grade as g
else:
    import method_grade as g

RUN = Path(os.environ.get("CATALOG_RUN", "runs/example-gaps-2026-12-20"))
ROOT = RUN / "03_method_pick"
MODELS = ["gemini-4-neon-high", "claude-opus-5-5", "gpt-6.2-sol"]


def terminal(*args):
    return json.loads(subprocess.check_output(["hc", *args]))


def launch(d, m, mode):
    g.budget()
    t = terminal(
        "run",
        "--bg",
        "--no-parent",
        "--label",
        "run=methodpick",
        "--",
        "bash",
        "_tools/method_read.sh",
        d.parent.name,
        m,
        str(d),
        mode,
    )["address"]
    while terminal("get", t)["state"] == "live":
        time.sleep(5)
    return t


def read(d, m):
    p = d / (m + ".jsonl")
    failure = d / (m + ".failure")
    if not p.exists() and not failure.exists():
        t = launch(d, m, "read")
        if not p.exists() and not failure.exists():
            screen = subprocess.check_output(["hc", "read", t], text=True)
            failure.write_text(
                "model refused"
                if re.search(
                    "invalid model|model.*(not found|not available|unsupported)", screen, re.I
                )
                else "no MCP output " + t
            )
    if failure.exists():
        raise ValueError(failure.read_text()[:160])
    rows = list(map(json.loads, p.read_text().splitlines()))
    sample = (d / "sample.txt").read_text().splitlines()
    if (
        len(set(sample)) != 12
        or [r["url"] for r in rows] != sample
        or len(rows) != 12
        or any(not set(g.FIELDS) <= r.keys() for r in rows)
    ):
        raise ValueError("invalid sample")
    return rows


def vote(votes):
    key = []
    counts = dict.fromkeys(votes, 0)
    for rows in zip(*votes.values(), strict=True):
        u = rows[0]["url"]
        result = {"url": u, "hard": rows[0].get("hard", ""), "human": []}
        for f in g.FIELDS:
            for candidate in rows:
                same = [
                    m for m, r in zip(votes, rows, strict=True) if g.equal(candidate[f], r[f], f, u)
                ]
                if len(same) >= 2:
                    result[f] = candidate[f]
                    for m in same:
                        counts[m] += 1
                    break
            else:
                result["human"].append(f)
        result["pending_clicks"] = sorted(
            {
                label
                for row in rows
                for label in [*row.get("pending_clicks", []), *row.get("clicks", {})]
            }
        )
        key.append(result)
    return key, counts


def collect(d):
    votes = {}
    notes = []
    for m in MODELS:
        if (d / "STOP").exists():
            return "site hold"
        try:
            votes[m] = read(d, m)
        except Exception as e:
            notes.append(f"{m} failed {e}")
            if "browser capacity" in str(e):
                (d / "models.md").write_text("\n".join([*notes, f"{len(votes)} valid reads"]))
                return "browser capacity"
            if re.search(r"captcha|403|429|challenge|block|access denied", str(e), re.I):
                (d / "models.md").write_text("\n".join(notes))
                return "site hold"
        (d / "models.md").write_text("\n".join(notes))
        if len(votes) >= 2 and not any(r["human"] for r in vote(votes)[0]):
            break
    if len(votes) < 2:
        (d / "models.md").write_text("\n".join([*notes, f"{len(votes)} valid reads"]))
        return "insufficient reads"
    key, counts = vote(votes)
    (d / "models.md").write_text("\n".join(notes + [f"{m} {n}/72" for m, n in counts.items()]))
    (d / "answer-key.jsonl").write_text("".join(json.dumps(r) + "\n" for r in key))
    if any(r["human"] for r in key):
        return "human review"
    if sum(bool(r["hard"]) for r in key) < 2:
        return "missing hard cases"
    return max(counts, key=counts.get)


def run(host):
    import shutil

    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", host):
        raise ValueError("host")
    dest = ROOT / host
    d = dest / str(time.time_ns())
    d.mkdir(parents=True, exist_ok=True)
    r = Path("manufacturers") / host / "03_survey/output" / (host + ".json")
    g.stale(r)
    previous = d / "previous"
    for name in ("answer-key.jsonl", "grade.json", "grade.md", "models.md", "check.md"):
        if (dest / name).is_file():
            previous.mkdir(exist_ok=True)
            (dest / name).rename(previous / name)
    status = "incomplete"
    try:
        discovery = RUN / "03_discover" / host
        if (discovery / "check.md").read_text().splitlines()[0].split()[0] != "pass" or any(
            not (discovery / name).read_text().strip()
            for name in ("worth.md", "worth-questions.md", "pre-run.md", "fields.txt")
        ):
            raise SystemExit("missing discovery pass or answers")
        shutil.copyfile(discovery / "sample.txt", d / "sample.txt")
        recipe = json.loads(r.read_text()) if r.exists() else {}
        recipe["domain"] = host
        recipe["needed"] = sorted({"sku", *(discovery / "fields.txt").read_text().split()})
        if not recipe.get("extractors"):
            recipe["extractors"] = json.loads((discovery / "extractors.json").read_text())
        g.budget()
        model, out = g.grade(d, recipe, collect)
        if model not in MODELS:
            status = model
            return False
        staged = d / r.name
        staged.write_text(json.dumps(recipe))
        g.publish(d, staged, out)
        r.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(staged, r)
        shutil.copyfile(d / "answer-key.jsonl", dest / "answer-key.jsonl")
        g.seal(dest, r, model, out)
        status = "pass"
        return True
    except (Exception, SystemExit) as e:
        status = str(e) if isinstance(e, SystemExit) else type(e).__name__
        return False
    finally:
        for file in ["models.md", "grade.json", "grade.md", "answer-key.jsonl"]:
            if (d / file).exists():
                shutil.copyfile(d / file, dest / file)
        result = "pass" if status == "pass" else f"fail: {status}"
        (dest / "check.md").write_text(f"{result}\nAttempt {d.name}\n")
        with (ROOT / ".summary").open("a") as guard:
            fcntl.flock(guard, fcntl.LOCK_EX)
            summary(host, d, status, r)


def summary(host, d, status, r):
    table = ROOT / "SUMMARY.md"
    lines = (
        table.read_text().splitlines()
        if table.exists()
        else [
            "| host | chosen method per field | locked model | scores | projected pages/hour | "
            "fields needing click | human fields |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    lines = [line for line in lines if not line.startswith(f"| {host} |")]
    key = d / "answer-key.jsonl"
    rows = list(map(json.loads, key.read_text().splitlines())) if key.exists() else []

    def labels(k):
        return ", ".join(sorted({v for row in rows for v in row.get(k, [])})) or (
            "none" if rows else "unknown"
        )

    methods = status
    model = scores = speed = "—"
    if status == "pass":
        lock = json.loads(g.lock_path(r).read_text())
        fields = lock["fields"]
        methods = ", ".join(f"{f} {p['method']}" for f, p in fields.items())
        model = lock["model"]
        scores = (
            f"{sum(lock['scores'][p['method']][f] for f, p in fields.items())}/{12 * len(fields)}"
        )
        costs = {
            ("http" if p["method"] == "embedded" else p["method"]): p["cost"]["seconds"]
            for p in fields.values()
        }
        speed = round(3600 / sum(max(2, c) for c in costs.values()))
    lines.append(
        f"| {host} | {methods} | {model} | {scores} | {speed} | "
        f"{labels('pending_clicks')} | {labels('human')} |"
    )
    table.write_text("\n".join(lines) + "\n")
    print(lines[-1], flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("host", nargs="?")
    group.add_argument("--all", action="store_true")
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    hosts = (
        [r["host"] for r in csv.DictReader((RUN / "01_gaps/quickwins.csv").open())][:20]
        if args.all
        else [args.host]
    )
    results = []
    for host in hosts:
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", host):
            parser.error("invalid host")
        with (ROOT / f".runner-{host}").open("a") as guard:
            fcntl.flock(guard, fcntl.LOCK_EX)
            results.append(run(host))
    sys.exit(int(not all(results)))
