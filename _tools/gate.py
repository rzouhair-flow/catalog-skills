#!/usr/bin/env python3
"""Stop gate for numbered stages. Standard library only.

    python _tools/gate.py runs/<slug>/03_survey     exit 0 only if 02_*/output/check.md says pass
    python _tools/gate.py --progress runs/<slug>/03_survey    check saved ticks during work
    python _tools/gate.py --status runs/<slug>      one line per stage: pass / fail: ... / not run

A check.md passes when its first line is `pass` or starts with `pass ` (e.g. `pass (rung 2)`).
The first stage has no gate. A stage listed in NEEDS gates on that stage instead of the one
before it (09_etim needs only 06_run, so ETIM can run without 07/08).
07_links requires proof of every discovery route (rule 2.8).
Opening a manufacturer stage prepares its evidence checklist. Status is read-only.
"""

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import browser_mcp
import follow_map
import host_capacity
import product_fields

STAGE = re.compile(r"^(\d\d)_")
NEEDS = {"09": "06"}
CHECKLIST = "discovery-checklist.md"
ITEM = re.compile(r"^- \[(.*?)\] ([A-Z]\d+) (.*)$", re.M)


def checklist(stage):
    template = stage / CHECKLIST
    if template.is_file():
        text = template.read_text(encoding="utf-8")
        current = (
            Path(__file__).resolve().parents[1] / "_templates/manufacturer/00_worth" / CHECKLIST
        )
        if stage.name == "00_worth":
            known = {item for _, item, _ in ITEM.findall(text)}
            for _, item, body in ITEM.findall(current.read_text(encoding="utf-8")):
                if item not in known:
                    text += f"\n- [ ] {item} {body}\n"
        return CHECKLIST, text
    contract = stage / "CONTEXT.md"
    if not (stage.parent / "00_worth").is_dir() or not contract.is_file():
        return CHECKLIST, ""
    items = []
    section = ""
    for line in contract.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        elif section in ("Process", "Check") and re.match(r"^ *(?:[0-9]+[.]|[a-z][.]|-) ", line):
            items.append(line.strip())
    items.append("Reconcile input and output counts, gaps and exceptions with source evidence.")
    return "checklist.md", "".join(f"- [ ] S{i} {step}\n" for i, step in enumerate(items, 1))


def prepare(stage):
    name, template = checklist(stage)
    if template:
        copy = stage / "output" / name
        copy.parent.mkdir(exist_ok=True)
        if not copy.exists():
            copy.write_text(template, encoding="utf-8")
        else:
            existing = {item for _, item, _ in ITEM.findall(copy.read_text(encoding="utf-8"))}
            missing = [
                f"- [ ] {item} {body}"
                for _, item, body in ITEM.findall(template)
                if item not in existing
            ]
            if missing:
                with copy.open("a", encoding="utf-8") as stream:
                    stream.write("\n" + "\n".join(missing) + "\n")


def product_route(url):
    return isinstance(url, str) and not re.search(
        r"(?:^|[/_-])(?:cart|checkout|privacy|line[-_]?card|catalogsearch|inspiration|training-manuals)(?:$|[./_-])",
        urlsplit(url).path,
        re.I,
    )


def route_evidence(out: Path) -> bool:
    record = json.loads((out / "routes.json").read_text())
    if (
        not isinstance(record, dict)
        or not product_route(record.get("url"))
        or record.get("url") not in (out / "sample.txt").read_text().splitlines()
    ):
        return False
    visible = record.get("visible")
    if (
        not isinstance(visible, dict)
        or visible.get("error") is not False
        or visible.get("blocked") is not False
    ):
        return False
    titles = visible.get("title")
    if (
        not isinstance(titles, list)
        or not titles
        or not isinstance(titles[0], str)
        or not titles[0].strip()
    ):
        return False
    trial = record.get("1")
    if not isinstance(trial, list) or not trial or not isinstance(trial[0], dict):
        return False
    browser = trial[0]
    start, end = browser.get("start"), browser.get("end")
    if not (isinstance(start, (int, float)) and isinstance(end, (int, float)) and end > start):
        return False
    if (
        browser.get("retry")
        or browser.get("blocked")
        or record.get("blocked")
        or record.get("retry")
    ):
        return False
    proxy = record.get("proxy")
    if (
        proxy == "disabled"
        and "proxies: no" not in Path("setup/answers.local.yaml").read_text().splitlines()
    ):
        return False
    if browser.get("error") or record.get("fallback") == "visible":
        if record.get("fallback") != "visible" or browser.get("error") not in (
            "obscura_panic",
            "incomplete",
            "timeout",
            "obscura_unavailable",
            "render_error",
        ):
            return False
        allowed = (200, "timeout", "incomplete", "unavailable")
        if record.get("direct") not in allowed or proxy not in (*allowed, "disabled"):
            return False
        if browser.get("status") not in (*allowed, None):
            return False
        # F9 requires an actual visible capture for this sample. F10 checks capacity separately.
        digest = hashlib.sha256(record["url"].encode()).hexdigest()
        for line in (out / "fallback.log").read_text().splitlines():
            if not line.startswith("{"):
                continue
            event = json.loads(line)
            if (
                isinstance(event, dict)
                and event.get("engine") == "visible"
                and event.get("event") == "visible_capture"
                and event.get("status") == 200
                and event.get("url_sha256") == digest
                and type(event.get("chars")) is int
                and event["chars"] > 0
            ):
                return True
        return False
    return (
        browser.get("status") == 200
        and browser.get("title") == titles[0]
        and record.get("direct") == 200
        and record.get("direct_title") == titles[0]
        and (proxy == "disabled" or (proxy == 200 and record.get("proxy_title") == titles[0]))
    )


def valid_session(trials, ua):
    clean, warm = trials
    for mode, load in (("clean", clean), ("warm", warm)):
        if (
            load["mode"] != mode
            or load["status"] != 200
            or load.get("error")
            or load["outcome"] != "saved"
            or load["hydration"] != (mode == "warm")
            or not isinstance(load["missing"], list)
            or not set(load["missing"]).issubset(product_fields.REQUIRED)
        ):
            return False
        if any(type(load[k]) is not int or load[k] < 0 for k in ("cookies_before", "cookies")):
            return False
    native = clean["native"]
    return (
        native == warm["native"]
        and native["ua"] == ua
        and all(isinstance(native[k], str) and native[k].strip() for k in ("platform", "locale"))
        and all(type(native[k]) is int and native[k] > 0 for k in ("width", "height"))
        and clean["cookies_before"] == 0
        and clean["cookies"] == warm["cookies_before"]
        and 0 < clean["start"] < clean["end"] <= warm["start"] < warm["end"]
    )


def ua_comparison(proof):
    return {
        name: [
            {"seconds": round(t["end"] - t["start"], 3), "missing": t["missing"]}
            for t in proof[key]
        ]
        for name, key in (("chrome", "trials"), ("catalogskills", "baseline"))
    }


def profile_evidence(out: Path, compare=False) -> bool:
    route = json.loads((out / "routes.json").read_text())
    proof = json.loads((out / "obscura.json").read_text())
    try:
        if (
            proof["url"] != route["url"]
            or route["url"] not in (out / "sample.txt").read_text().splitlines()
            or not product_route(route["url"])
            or not valid_session(proof["trials"], browser_mcp.OBSCURA_UA)
        ):
            return False
        clean, warm = proof["trials"]
        selected = int(len(warm["missing"]) < len(clean["missing"]))
        if (
            warm["end"] > route["visible_start"]
            or route["obscura_selected"] != selected
            or route["1"][0]["start"] != proof["trials"][selected]["start"]
        ):
            return False
        if not compare:
            return True
        baseline = proof["baseline"]
        return (
            valid_session(baseline, browser_mcp.BASELINE_UA)
            and proof["baseline_url"] == route["url"]
            and clean["end"] <= baseline[0]["start"] < baseline[1]["end"] <= route["visible_start"]
            and all(
                clean["native"][k] == baseline[0]["native"][k]
                for k in ("platform", "locale", "width", "height")
            )
            and route["ua_comparison"] == ua_comparison(proof)
        )
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        return False


def discovery_proof(out: Path, item: str, files: list[Path]) -> bool:
    required = {
        "B5": "sample.txt",
        "F6": "model-bench.md",
        "F9": "routes.json",
        "F10": "capacity.json",
        "F11": "obscura.json",
        "F12": "obscura.json",
        "G1": "fields.csv",
        "G5": "source-map.csv",
        "G6": "source-map.csv",
    }
    name = "field-report.md" if item.startswith("P") else required.get(item)
    if not name:
        return True
    if out / name not in files or not (out / name).is_file() or not (out / name).stat().st_size:
        return False
    try:
        if item in ("F11", "F12"):
            return out / "routes.json" in files and profile_evidence(out, compare=item == "F12")
        if item == "F9":
            return route_evidence(out)
        if item == "F10":
            host_capacity.capacity(out)
    except (OSError, ValueError):
        return False
    return True


def checklist_state(stage: Path):
    name, template = checklist(stage)
    out = stage / "output"
    copy = out / name
    text = copy.read_text(encoding="utf-8") if copy.is_file() else ""
    wanted = {item: body for _, item, body in ITEM.findall(template)}
    if template:
        for _, item, body in ITEM.findall(text):
            wanted.setdefault(item, body.partition(" =>")[0])
    states = dict.fromkeys(wanted, "open")
    seen = set()
    for mark, item, rest in ITEM.findall(text):
        if item in seen:
            states[item] = "invalid"
            continue
        seen.add(item)
        if mark in (" ", "/", "!"):
            states[item] = {" ": "open", "/": "active", "!": "blocked"}[mark]
            continue
        states[item] = "invalid"
        body, _, proof = rest.rpartition(" =>")
        if body.strip() != wanted.get(item, body.strip()):
            continue
        names = [w.strip("`,;:()") for w in proof.split()]
        files = [out / n for n in names if Path(n).name == n and n not in (name, "check.md")]
        proven = mark == "x" and any(p.is_file() and p.stat().st_size for p in files)
        exempt = mark == "n/a" and proof.strip() and item not in ("F9", "F10", "F11", "F12")
        if proven and (stage.name != "00_worth" or discovery_proof(out, item, files)):
            states[item] = "verified"
        elif exempt:
            states[item] = "exempt"
    return states


def unfinished(stage: Path) -> list[str]:
    return [
        item
        for item, state in checklist_state(stage).items()
        if state not in ("verified", "exempt")
    ]


def progress(stage: Path) -> int:
    states = checklist_state(stage)
    if not states or not (stage / "output" / checklist(stage)[0]).is_file():
        print("Missing checklist. Run the stage gate first.")
        return 2
    counts = list(states.values())
    print(
        f"{stage.name} verified={counts.count('verified')}/{len(states)} "
        f"exempt={counts.count('exempt')}"
    )
    for state in ("active", "blocked", "invalid", "open"):
        ids = [item for item, value in states.items() if value == state]
        if ids:
            print(state, *ids)
    return int("invalid" in counts)


def verdict(stage: Path) -> str:
    check = stage / "output" / "check.md"
    if not check.is_file():
        return "not run"
    lines = check.read_text(encoding="utf-8").splitlines()
    first = lines[0].strip() if lines and lines[0].strip() else "fail: empty check.md"
    if passed(first) and (left := unfinished(stage)):
        hint = " (check capacity.json and trial logs)" if "F10" in left else ""
        return f"fail: {checklist(stage)[0]} unfinished: {' '.join(left)}{hint}"
    if (
        passed(first)
        and (stage.parent / "00_worth").is_dir()
        and (problem := product_fields.check_stage(stage))
    ):
        return f"fail: required product fields: {problem}"
    if passed(first) and stage.name == "00_worth" and (stage / CHECKLIST).is_file():
        try:
            host_capacity.capacity(stage / "output")
        except (OSError, ValueError) as error:
            return f"fail: capacity.json {error}"
    if (
        passed(first)
        and stage.name.startswith("07_")
        and (bad := follow_map.problems(stage.parent))
    ):
        return f"fail: discovery map not followed: {'; '.join(bad)}"
    return first


def passed(text: str) -> bool:
    return text == "pass" or text.startswith("pass ")


def stages(workspace: Path) -> list[Path]:
    return sorted(p for p in workspace.iterdir() if p.is_dir() and STAGE.match(p.name))


def gate(stage: Path) -> int:
    m = STAGE.match(stage.name)
    if not m or not stage.is_dir():
        print(f"not a stage folder: {stage}")
        return 2
    worth = stage.parent / "00_worth"
    if stage.name in ("02_discover", "06_run") and worth.is_dir():
        result = verdict(worth)
        if not passed(result):
            print(f"blocked by discovery — {result}")
            return 1
    earlier = [p for p in stages(stage.parent) if p.name < stage.name]
    if not earlier:
        prepare(stage)
        print(f"open: {stage.name} is the first stage")
        return 0
    need = NEEDS.get(m[1])
    prev = (
        next((p for p in earlier if p.name.startswith(need + "_")), earlier[-1])
        if need
        else earlier[-1]
    )
    v = verdict(prev)
    if passed(v):
        prepare(stage)
        print(f"open: {prev.name} passed")
        return 0
    print(f"STOP: {prev.name} -> {v}. Fix that stage (or log the gap) before {stage.name}.")
    return 1


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "--progress":
        return progress(Path(argv[1]))
    if len(argv) == 2 and argv[0] == "--status":
        for s in stages(Path(argv[1])):
            print(f"{s.name}: {verdict(s)}")
        return 0
    if len(argv) == 1:
        return gate(Path(argv[0]).resolve())
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
