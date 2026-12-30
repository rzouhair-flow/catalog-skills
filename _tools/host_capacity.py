"""Validate per-manufacturer discovery trials and print the proven browser count."""

import json
import sys
from pathlib import Path


def capacity(out):
    record = json.loads((out / "capacity.json").read_text())
    if not isinstance(record, dict):
        raise ValueError("expected capacity object")
    requested = record.get("requested")
    ceiling = record.get("ceiling")
    trials = record.get("trials")
    if type(ceiling) is not int or ceiling < 1 or not isinstance(trials, list) or not trials:
        raise ValueError("missing browser ceiling or trials")
    if requested is not None and (type(requested) is not int or not 1 <= requested <= ceiling):
        raise ValueError("requested browsers outside host capacity")
    best = 0
    for index, trial in enumerate(trials, 1):
        target = requested or index
        if not isinstance(trial, dict) or target > ceiling or trial.get("browsers") != target:
            raise ValueError(f"expected trial with {target} browsers")
        if trial.get("result") in ("timeout", "rate_limit", "block", "incomplete"):
            if requested or not best or index != len(trials):
                raise ValueError("unresolved browser trial")
            break
        if (
            trial.get("result") != "clean"
            or type(trial.get("verified")) is not int
            or trial["verified"] < target
        ):
            raise ValueError("need a verified page from every browser")
        best = target
    else:
        if best != (requested or ceiling):
            raise ValueError("unfinished capacity trials")
    if type(record.get("selected")) is not int or record["selected"] != best:
        raise ValueError(f"expected selected={best}")
    return best


if __name__ == "__main__":
    try:
        print(capacity(Path(sys.argv[1]) / "00_worth/output"))
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
