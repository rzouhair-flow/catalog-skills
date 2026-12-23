#!/usr/bin/env python3
"""Stop gate for numbered stages. Standard library only.

    python _tools/gate.py runs/<slug>/03_survey     exit 0 only if 02_*/output/check.md says pass
    python _tools/gate.py --status runs/<slug>      one line per stage: pass / fail: ... / not run

A check.md passes when its first line is `pass` or starts with `pass ` (e.g. `pass (rung 2)`).
The first stage has no gate. A stage listed in NEEDS gates on that stage instead of the one
before it (09_etim needs only 06_run, so ETIM can run without 07/08).
07_links passes only when `follow_map.py check` proves every route of the discovery map was followed (rule 2.8).
A stage folder holding discovery-checklist.md also needs every item finished in its output/ copy.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import follow_map  # noqa: E402

STAGE = re.compile(r"^(\d\d)_")
NEEDS = {"09": "06"}
CHECKLIST = "discovery-checklist.md"
ITEM = re.compile(r"^- \[(.*?)\] ([A-Z]\d+) (.*)$", re.M)


def unfinished(stage: Path) -> list[str]:
    """Checklist ids not proven: [x] must name a file in output/, [n/a] must give a reason."""
    template = stage / CHECKLIST
    if not template.is_file():  # stages without a checklist, and workspaces older than it
        return []
    out = stage / "output"
    copy = out / CHECKLIST
    text = copy.read_text(encoding="utf-8") if copy.is_file() else ""
    done = set()
    for mark, item, rest in ITEM.findall(text):
        proof = rest.partition("=>")[2].strip()
        names = [w.strip("`,;:()") for w in proof.split()]
        files = [n for n in names if n and n not in (CHECKLIST, "check.md") and (out / n).is_file()]
        if (mark == "x" and files) or (mark == "n/a" and proof):
            done.add(item)
    wanted = [item for _, item, _ in ITEM.findall(template.read_text(encoding="utf-8"))]
    return [item for item in wanted if item not in done]


def verdict(stage: Path) -> str:
    check = stage / "output" / "check.md"
    if not check.is_file():
        return "not run"
    lines = check.read_text(encoding="utf-8").splitlines()
    first = lines[0].strip() if lines and lines[0].strip() else "fail: empty check.md"
    if passed(first) and (left := unfinished(stage)):
        return f"fail: {CHECKLIST} unfinished: {' '.join(left)}"
    if passed(first) and stage.name.startswith("07_"):
        if bad := follow_map.problems(stage.parent):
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
    earlier = [p for p in stages(stage.parent) if p.name < stage.name]
    if not earlier:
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
        print(f"open: {prev.name} passed")
        return 0
    print(f"STOP: {prev.name} -> {v}. Fix that stage (or log the gap) before {stage.name}.")
    return 1


def main(argv: list[str]) -> int:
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
