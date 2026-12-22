"""Rebuild deliverables/INDEX.md from each <category>/CARD.md. Run: python3 -I deliverables/_tools/index.py

Flags files on disk that no card lists, and card rows whose file is missing.
"""
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"built", "sent", "imported", "superseded"}


def card_rows(card: Path) -> tuple[str, list[list[str]]]:
    lines = card.read_text().splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), card.parent.name)
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines if l.startswith("| `")]
    return title, rows


out, problems = [], []
for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
    card = d / "CARD.md"
    if not card.exists():
        problems.append(f"`{d.name}/` has no CARD.md")
        continue
    title, rows = card_rows(card)
    listed = set()
    for r in rows:
        name = r[0].strip("`")
        listed.add(name.rstrip("/"))
        if not (d / name).exists():
            problems.append(f"`{d.name}/{name}` is in the card but not on disk")
        if r[2] not in STATUSES:
            problems.append(f"`{d.name}/{name}` has unknown status `{r[2]}`")
    for f in sorted(d.iterdir()):
        if f.name != "CARD.md" and f.name not in listed:
            problems.append(f"`{d.name}/{f.name}` is on disk but not in the card")
        elif f.name != "CARD.md" and not re.match(r"\d{4}-\d{2}-\d{2}-", f.name):
            problems.append(f"`{d.name}/{f.name}` does not start with a date")
    live = [r for r in rows if r[2] != "superseded"]
    latest = live[0] if live else None
    out.append(
        f"| [{d.name}]({d.name}/CARD.md) | {title.split(':')[0]} | "
        + (f"{latest[0]} | {latest[1]} | {latest[2]} | {latest[3]} |" if latest else "- | - | - | - |")
        + f" {len(rows)} |"
    )

stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
text = [
    "# Deliverables index (generated: do not edit)",
    "",
    f"Built {stamp} by `_tools/index.py` from each `CARD.md`. Rules and routing: [AGENTS.md](AGENTS.md). Ingestions: [INGEST-LOG.md](INGEST-LOG.md).",
    "",
    "| Category | What | Latest file | Rows | Status | Ingested | Files |",
    "|---|---|---|---|---|---|---|",
    *out,
    "",
    "## Problems",
    "",
    *([f"- {p}" for p in problems] or ["None."]),
    "",
]
(ROOT / "INDEX.md").write_text("\n".join(text))
print(f"INDEX.md: {len(out)} categories, {len(problems)} problems")
