"""Validate per-manufacturer discovery trials and print the proven browser count."""

import csv
import json
import math
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


def references(path, width):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    refs = {}
    for row in rows:
        if not all((row.get(k) or "").strip() for k in ("url", "sku", "name")):
            raise ValueError("trial CSV needs url,sku,name")
        refs[row["url"]] = (row["sku"], row["name"])
    if len(rows) != width or len(refs) != width:
        raise ValueError("need one distinct product URL per browser")
    return refs


def observation(body, value):
    text = " ".join(body.split())
    match = re.search(r"(?<!\w)" + re.escape(" ".join(value.split())) + r"(?!\w)", text, re.I)
    return text[max(0, match.start() - 32) : match.end() + 32] if match else ""


def trial_passes(out, target, products):
    refs = references(out / f"capacity-{target}.csv", target)
    if not refs.keys() <= products or len({urlsplit(u).netloc for u in refs}) != 1:
        raise ValueError("trial URLs must belong to the manufacturer inventory")
    data = json.loads((out / f"capacity-{target}.json").read_text())
    if not isinstance(data, dict) or data.get("engine") not in ("obscura", "chromium", "visible"):
        raise ValueError("missing browser evidence")
    loads = data.get("loads")
    if not isinstance(loads, list) or len(loads) != target:
        raise ValueError("need one measured load per browser")
    workers = set()
    starts, ends = [], []
    clean = True
    for row in loads:
        if not isinstance(row, dict):
            raise ValueError("invalid load")
        worker, url = row.get("worker"), row.get("url")
        if type(worker) is not int or not 0 <= worker < target or worker in workers:
            raise ValueError("expected distinct browser workers")
        if not isinstance(url, str) or url not in refs:
            raise ValueError("expected distinct measured URLs")
        workers.add(worker)
        sku, name = refs.pop(url)
        start, end = row.get("start"), row.get("end")
        if not all(type(t) in (int, float) and math.isfinite(t) and t > 0 for t in (start, end)):
            raise ValueError("missing navigation timestamps")
        if end <= start:
            raise ValueError("invalid navigation duration")
        starts.append(start)
        ends.append(end)
        result = row.get("result")
        if result == "verified":
            for key, expected in (("sku", sku), ("name", name)):
                proof = row.get(key)
                if (
                    row.get("status") != 200
                    or not isinstance(proof, str)
                    or not observation(proof, expected)
                ):
                    raise ValueError("missing verified product evidence")
        elif result in ("timeout", "rate_limit", "block", "incomplete"):
            clean = False
        else:
            raise ValueError("invalid trial result")
    return clean and max(starts) < min(ends)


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
    products = set((out / "products.txt").read_text().splitlines())
    best = 0
    for index, trial in enumerate(trials, 1):
        target = requested or index
        if trial != {"browsers": target} or target > ceiling or (requested and index > 1):
            raise ValueError(f"expected trial with {target} browsers and measured evidence")
        if not trial_passes(out, target, products):
            if requested or not best or index != len(trials):
                raise ValueError("unresolved browser trial")
            break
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
