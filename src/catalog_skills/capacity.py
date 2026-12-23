"""How many unrelated jobs to run at once. Memory never limits a run (decision D29).

    python -m catalog_skills.capacity                 # slots per job kind
    python -m catalog_skills.capacity --want browser=3 fetch=2

Caps visible browsers and never suggests more than the CPU count allows.
"""

from __future__ import annotations

import argparse
import json
import os

KINDS = ("browser", "fetch", "pdf", "subagent")
MAX_BROWSERS = 2      # visible windows: more fights for focus and trips bot screens
MAX_TOTAL = 6         # beyond this, rate limits and review load are the limit


def slots(cpus: int, want: dict[str, int] | None = None) -> dict[str, object]:
    """Jobs allowed per kind, and what a concrete mix is granted."""
    cap_total = max(1, min(MAX_TOTAL, cpus - 2))
    cap = {k: min(cap_total, MAX_BROWSERS) if k == "browser" else cap_total for k in KINDS}
    out: dict[str, object] = {"max_total_jobs": cap_total, "max_per_kind": cap}
    if want:  # grant in order until the total runs out
        granted, left = {}, cap_total
        for kind, k in want.items():
            granted[kind] = min(k, cap[kind], left)
            left -= granted[kind]
        out["granted"] = granted
        out["queued"] = {k: want[k] - granted[k] for k in want if want[k] > granted[k]}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="capacity")
    ap.add_argument("--want", nargs="*", default=[], help="kind=count, e.g. browser=2 fetch=3")
    a = ap.parse_args(argv)
    want = {k: int(v) for k, v in (w.split("=") for w in a.want)} or None
    print(json.dumps(slots(os.cpu_count() or 2, want), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
