"""Repair saved discovery samples, offline unless explicitly approved."""

import argparse
import json
import multiprocessing
import re
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from _tools import gate

from . import process as job
from .budget import Budget


def resume(host, limit=0):
    o = job.out(host)
    if not (o.parent / "discovery-checklist.md").is_file() or not (o / "products.txt").is_file():
        raise ValueError("need manufacturer discovery checklist and products.txt")
    if gate.passed(gate.verdict(o.parent)):
        return {"host": host, "stage": "already passed"}
    job.checkpoint(o)
    gate.prepare(o.parent)
    job.restore_false_hold(o)
    job.retry_missing_proof(o)
    path = o / "discovery-state.json"
    state = job.read(path)
    if (
        state.get("stage") == "retry scheduled"
        and (state.get("next_utc") or 0) > time.time()
        and not job.held(o)
    ):
        return state
    item = {"domain": host}
    job.offline(item)
    state = job.read(path)
    if limit and (
        state["stage"] == "repair queued"
        or (state["stage"] == "retry scheduled" and state["next_utc"] <= time.time())
    ):
        job.process(item, limit)
    return job.read(path)


def initialize(budget):
    job.routes.budget = budget


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domains", nargs="+")
    parser.add_argument("--live", action="store_true", help="retry approved samples")
    args = parser.parse_args(argv)
    items = []
    for h in dict.fromkeys(args.domains):
        if not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]*\.)+[a-z]{2,}", h):
            parser.error("expected lower-case domain names")
        items.append({"domain": h})
    limit = 0
    if args.live:
        result = subprocess.run(
            ["bash", "setup/doctor.sh", "--capacity"], capture_output=True, text=True
        )
        if result.returncode:
            parser.error(result.stdout or "check setup/doctor.sh --capacity")
        limit = int(result.stdout.split()[0])
        if limit == 0 or limit < -1:
            parser.error("browser capacity unavailable")
    failed = False
    ordered = job.retry_order(items, time.time())
    # Each host owns browser cache, stderr capture and evidence in one process.
    if args.live and len(items) > 1:
        ctx = multiprocessing.get_context("spawn")
        with ProcessPoolExecutor(
            max_workers=len(items),
            mp_context=ctx,
            initializer=initialize,
            initargs=(Budget(ctx, limit),),
        ) as pool:
            jobs = {pool.submit(resume, item["domain"], limit): item["domain"] for item in ordered}
            for future in as_completed(jobs):
                try:
                    state = future.result()
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    state = {"host": jobs[future], "error": type(exc).__name__, "reason": str(exc)}
                    failed = True
                print(json.dumps(state), flush=True)
    else:
        for item in ordered:
            try:
                state = resume(item["domain"], limit)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                state = {"host": item["domain"], "error": type(exc).__name__, "reason": str(exc)}
                failed = True
            print(json.dumps(state), flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
