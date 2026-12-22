"""How many unrelated jobs to run at once, from the memory free NOW (not the total).

    python -m catalog_skills.capacity                 # slots per job kind
    python -m catalog_skills.capacity --want browser=3 fetch=2

Keeps a reserve for the user's own apps, caps visible browsers, and never suggests more
than the CPU count allows. Re-run it before each new wave: memory changes as jobs start.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import subprocess

GB = 1024 ** 3
# measured/typical resident memory per job kind on this pack
COST_GB = {
    "browser": 1.2,   # visible Playwright MCP browser (Chromium + node)
    "fetch": 0.4,     # resolve / links_only / survey (httpx + HTML parsing)
    "pdf": 0.8,       # PDF text + OCR/vision rendering
    "subagent": 0.3,  # a model subagent: local process only, tokens are the real cost
}
MAX_BROWSERS = 2      # visible windows: more fights for focus and trips bot screens
MAX_TOTAL = 6         # beyond this, rate limits and review load, not RAM, are the limit


def memory() -> tuple[float, float]:
    """(available, total) in GB. macOS: free + inactive + speculative pages."""
    if platform.system() == "Darwin":
        total = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"]))
        vm = subprocess.check_output(["vm_stat"], text=True)
        page = int(re.search(r"page size of (\d+)", vm).group(1))
        pages = sum(int(m.group(1)) for k in ("free", "inactive", "speculative")
                    if (m := re.search(rf"Pages {k}:\s+(\d+)", vm)))
        return pages * page / GB, total / GB
    from pathlib import Path
    info = dict(re.findall(r"(\w+):\s+(\d+) kB", Path("/proc/meminfo").read_text()))
    return int(info["MemAvailable"]) / 1024 ** 2, int(info["MemTotal"]) / 1024 ** 2


def slots(available_gb: float, total_gb: float, cpus: int,
          want: dict[str, int] | None = None) -> dict[str, object]:
    """Jobs allowed per kind. Reserve: 25% of total or 6 GB, whichever is larger."""
    reserve = max(0.25 * total_gb, 6.0)
    budget = max(0.0, available_gb - reserve)
    cap_total = max(1, min(MAX_TOTAL, cpus - 2))
    out: dict[str, object] = {"available_gb": round(available_gb, 1),
                              "reserve_gb": round(reserve, 1), "budget_gb": round(budget, 1),
                              "max_total_jobs": cap_total}
    per_kind = {k: max(0, min(cap_total, int(budget // c))) for k, c in COST_GB.items()}
    per_kind["browser"] = min(per_kind["browser"], MAX_BROWSERS)
    out["max_per_kind"] = per_kind
    if want:  # a concrete mix: grant in order until budget or total runs out
        granted, left, n = {}, budget, 0
        for kind, k in want.items():
            g = 0
            while g < k and n < cap_total and left >= COST_GB[kind] and \
                    (kind != "browser" or g < MAX_BROWSERS):
                g, n, left = g + 1, n + 1, left - COST_GB[kind]
            granted[kind] = g
        out["granted"] = granted
        out["queued"] = {k: want[k] - granted[k] for k in want if want[k] > granted[k]}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="capacity")
    ap.add_argument("--want", nargs="*", default=[], help="kind=count, e.g. browser=2 fetch=3")
    a = ap.parse_args(argv)
    want = {k: int(v) for k, v in (w.split("=") for w in a.want)} or None
    avail, total = memory()
    print(json.dumps(slots(avail, total, os.cpu_count() or 2, want), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
