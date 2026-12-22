"""Remaining uncaptured line indexes of one host, split evenly over proxies.

usage: python3 -I remain.py <host> <JOB> <p1,p2,...>
prints: <n remaining> <p1>:<a-b,c-d> <p2>:<...>   (0-based, inclusive; feed to range prompts)
A line counts as captured when any <JOB>-capture/**/res-*.json record has its URL in 'ref'
and an 'st' value. Check the result against the agents' progress.txt: a lead that stores
records in another shape is missed here.
"""

import glob
import json
import sys


def load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def ranges(indexes):
    out, start, prev = [], None, None
    for i in indexes:
        if start is None:
            start = prev = i
        elif i == prev + 1:
            prev = i
        else:
            out.append(f"{start}-{prev}")
            start = prev = i
    if start is not None:
        out.append(f"{start}-{prev}")
    return ",".join(out)


def main():
    host, job, proxies = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    base = f"manufacturers/{host}"
    with open(f"{base}/02_discover/output/{job}-ref-urls.txt") as fh:
        urls = [line.strip() for line in fh if line.strip()]
    done = set()
    pattern = f"{base}/06_run/output/{job}-capture/**/res-*.json"
    for path in glob.glob(pattern, recursive=True):
        data = load(path)
        if isinstance(data, dict):
            data = data.get("results", data.get("records", []))
        for rec in data if isinstance(data, list) else []:
            if isinstance(rec, dict) and rec.get("st") is not None:
                done.add(rec.get("ref"))
    todo = [i for i, url in enumerate(urls) if url not in done]
    n, k = len(todo), len(proxies)
    parts = [f"{p}:{ranges(todo[c * n // k:(c + 1) * n // k])}" for c, p in enumerate(proxies)]
    print(n, " ".join(parts))


if __name__ == "__main__":
    main()
