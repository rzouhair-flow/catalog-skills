import csv
from concurrent.futures import ThreadPoolExecutor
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
MODELS = ["claude-opus-5-5", "gpt-6.2-sol"]
if os.environ.get("CATALOG_MODEL_AGENT") == "claude":
    MODELS = ["claude-opus-5-5", "claude-sonnet-5-6"]
OFFLINE_CODEX_PAIR = os.environ.get("CATALOG_METHOD_READERS") == "terra-sol"
if OFFLINE_CODEX_PAIR:
    MODELS = ["gpt-6.1-terra", "gpt-6.2-sol"]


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
        "env",
        f"PATH={os.environ['PATH']}",
        "bash",
        "_tools/method_read.sh",
        d.parent.name,
        m,
        str(d),
        mode,
    )["address"]
    while terminal("get", t)["state"] == "live":
        time.sleep(0.5)
    return t


def read(d, m):
    p = d / (m + ".jsonl")
    failure = d / (m + ".failure")
    if not p.exists() and not failure.exists():
        t = launch(d, m, "cached" if (d / "snapshot-input.txt").exists() else "read")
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
    sample = g.sample_urls(d)
    if (
        [r["url"] for r in rows] != sample
        or any(not set(g.FIELDS) <= r.keys() for r in rows)
    ):
        raise ValueError("invalid sample")
    return rows


MAX_INPUT = 1_500_000  # characters for all sample pages; 1.79M passed, but 1.96M was 1.06M tokens, over the readers' 1M (2026-12-24)


def without_site_frame(body):
    """Page body without scripts, styles, menus and footers. JSON data and any header or footer holding the h1 stay."""
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(body, "html.parser")
    for tag in soup.select("style, script, svg, header, header nav, footer"):
        if tag.decomposed or "json" in (tag.get("type") or "") or tag.find("h1"):
            continue
        tag.decompose()
    for tag in soup.select(".MenuPane > *, .dnnTextPanel"):  # DNN sites: menu pane modules (one may hold the product header), and the login editor box
        if tag.decomposed or tag.find("h1") or tag.select_one(".child-header"):
            continue
        if "MenuPane" in (tag.parent.get("class") or []) or "Select the editor to use" in tag.get_text():
            tag.decompose()
    for tag in soup.select("#downloads[data-initial-data]"):  # LMPG sites: each file entry repeats 6 KB of icon sizes; title and link stay
        try:
            groups = json.loads(tag["data-initial-data"])["list"]
            for item in (item for group in groups for item in group["files"]):
                item.pop("image_icon", None)
                item.pop("image", None)
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        tag["data-initial-data"] = json.dumps({"list": groups}, ensure_ascii=False)
    return str(soup)


def prepare_snapshots(d, supplement=None):
    from bs4 import BeautifulSoup

    sample = g.sample_urls(d)
    extra = {}
    if supplement:
        rows = [json.loads(line) for line in supplement.read_text().splitlines()]
        allowed = {"page_url", "rendered_text", "rendered_configurator_text", "page_links", "captured_responses"}
        if ([row.get("page_url") for row in rows] != sample
                or any(set(row) - allowed - {"excluded_unmatched_response_urls"} for row in rows)):
            raise SystemExit("source supplement must contain only saved evidence in sample URL order")
        extra = {row["page_url"]: {k: v for k, v in row.items() if k in allowed - {"page_url"}}
                 for row in rows}
    sections = []
    for url in sample:
        soup = BeautifulSoup(g.cached_html(url), "html.parser")
        main = soup.find("main")
        if main is None or not (main.get_text(strip=True) or main.find("img")):  # empty <main> shell: the product stands outside it
            main = soup.body
        if main is None:
            raise SystemExit(f"no product body in cached HTML: {url}")
        for control in main.select('input[type="hidden"], input[type="password"]'):
            control.decompose()
        for tag in main.select("[nonce]"):
            del tag["nonce"]
        metadata = soup.select('head meta[property^="og:"], head meta[name="description"], '
                               'head script[type="application/ld+json"]')
        record = {"url": url, "metadata": [str(tag) for tag in metadata], "body": str(main)}
        if url in extra:
            record["saved_source"] = extra[url]
        sections.append(json.dumps(record, ensure_ascii=False))
    if sum(map(len, sections)) > MAX_INPUT:  # the readers answer "Prompt is too long": drop what is the same on every page
        for i, line in enumerate(sections):
            record = json.loads(line)
            record["body"] = without_site_frame(record["body"])
            sections[i] = json.dumps(record, ensure_ascii=False)
    (d / "snapshot-input.txt").write_text("\n".join(sections) + "\n")


def vote(votes):
    key = []
    counts = dict.fromkeys(votes, 0)
    for rows in zip(*votes.values(), strict=True):
        u = rows[0]["url"]
        result = {"url": u, "hard": rows[0].get("hard", ""), "human": []}
        for f in g.FIELDS:
            for candidate in rows:
                same = [m for m, r in zip(votes, rows, strict=True)
                        if f not in candidate.get("unresolved", []) and f not in r.get("unresolved", [])
                        and g.equal(candidate[f], r[f], f, u)]
                if len(same) >= 2:
                    result[f] = candidate[f]
                    for m in same:
                        counts[m] += 1
                    break
            else:
                if f == "image":
                    result["image"] = ""
                    result["image_review"] = True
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
    if (d / "STOP").exists():
        return "site hold"
    with ThreadPoolExecutor(len(MODELS)) as pool:
        readings = {m: pool.submit(read, d, m) for m in MODELS}
    for m, result in readings.items():
        try:
            votes[m] = result.result()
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
    (d / "models.md").write_text("\n".join(notes + [f"{m} {n}/{len(key) * len(g.FIELDS)}" for m, n in counts.items()]))
    (d / "answer-key.jsonl").write_text("".join(json.dumps(r) + "\n" for r in key))
    if any(r["human"] for r in key):
        return "human review"
    if sum(bool(r["hard"]) for r in key) < 2:
        return "missing hard cases"
    return max(counts, key=counts.get)


def run(host, *, cache_only=False, supplement=None):
    import shutil

    if OFFLINE_CODEX_PAIR and not cache_only:
        raise SystemExit("the Terra/Sol reader pair requires --cache-only")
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
        note = discovery / "reader-note.txt"
        if note.is_file():
            shutil.copyfile(note, d / note.name)
        recipe = json.loads(r.read_text()) if r.exists() else {}
        recipe["domain"] = host
        recipe["needed"] = sorted({"sku", *(discovery / "fields.txt").read_text().split()})
        if cache_only:
            recipe["cache_only"] = True
            prepare_snapshots(d, supplement)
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
            f"{sum(lock['scores'][p['method']][f] for f, p in fields.items())}/{len(rows) * len(fields)}"
        )
        costs = {
            ("http" if p["method"] == "embedded" else p["method"]): p["cost"]["seconds"]
            for p in fields.values()
        }
        speed = round(3600 / max(0.001, sum(costs.values())))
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
    parser.add_argument("--cache-only", action="store_true", help="qualify from saved HTML without reopening pages")
    parser.add_argument("--source-supplement", type=Path, help="saved source-only JSONL in sample URL order")
    args = parser.parse_args()
    if args.source_supplement and (not args.cache_only or args.all):
        parser.error("--source-supplement requires one host in --cache-only mode")
    ROOT.mkdir(parents=True, exist_ok=True)
    hosts = (
        [r["host"] for r in csv.DictReader((RUN / "01_gaps/quickwins.csv").open())]
        if args.all
        else [args.host]
    )
    hosts = list(dict.fromkeys(hosts))
    for host in hosts:
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", host):
            parser.error("invalid host")
        note = RUN / "03_discover" / host / "supplement.jsonl"
        if note.is_file() and not args.source_supplement:  # forgotten three times: the readers then never see the format note
            parser.error(f"a format note is prepared: add --cache-only --source-supplement {note}")

    def qualify(host):
        with (ROOT / f".runner-{host}").open("a") as guard:
            fcntl.flock(guard, fcntl.LOCK_EX)
            return run(host, cache_only=args.cache_only, supplement=args.source_supplement)

    with ThreadPoolExecutor(max_workers=len(hosts) or 1) as pool:
        results = list(pool.map(qualify, hosts))
    sys.exit(int(not all(results)))
