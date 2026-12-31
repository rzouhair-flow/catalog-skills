"""Report requested jobs without reserving CPUs or limiting browsers."""

from __future__ import annotations

import argparse
import json
import os

KINDS = ("browser", "fetch", "pdf", "subagent")


def slots(cpus: int, want: dict[str, int] | None = None) -> dict[str, object]:
    out = {"cpus": cpus, "max_total_jobs": None, "max_per_kind": dict.fromkeys(KINDS)}
    if want:
        if any(k not in KINDS or v < 0 for k, v in want.items()):
            raise ValueError("Expected nonnegative browser, fetch, pdf or subagent counts")
        out.update(granted=want.copy(), queued={})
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
