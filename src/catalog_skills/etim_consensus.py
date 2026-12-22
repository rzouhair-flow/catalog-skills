"""Multi-model consensus for stage 09's model tier (decision D19). Offline; no network.

Each voter (a different model) answers the same ballot blind; tally keeps a class only when
voters agree.

    uv run python -m catalog_skills.etim_consensus ballot --out <M>/09_etim/output [--redo-none]
    # voters write <out>/consensus/votes-<voter>.csv (key,class_id,confidence,rationale)
    uv run python -m catalog_skills.etim_consensus tally --out <M>/09_etim/output \
        --voters gemini,claude
    # disagreements -> <out>/consensus/disputes.jsonl for a tie-break voter, then:
    uv run python -m catalog_skills.etim_consensus tally --out <M>/09_etim/output \
        --voters gemini,claude,codex
    uv run python -m catalog_skills.etim_local --workspace <M> --merge

ballot: one line per needs-model.jsonl key (with --redo-none: only keys not yet decided with a
class in model-decisions.csv; decided classes are carried over as-is). A vote outside the key's
candidates counts as none. tally: 2 voters agree -> that class (confidence = mean + 0.05, max
0.95); 3 voters -> a 2-of-3 majority; otherwise none, listed in disputes.jsonl (a ballot
without the votes, so the tie-break stays blind).
Writes model-decisions.csv and consensus/consensus.csv.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

DECISION_COLUMNS = ["key", "class_id", "confidence", "rationale", "evidence"]


def _jsonl(p: Path) -> list[dict]:
    with open(p) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _csv(p: Path) -> list[dict]:
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def _cdir(out: Path) -> Path:
    d = out / "consensus"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _decisions(out: Path) -> dict[str, dict]:
    p = out / "model-decisions.csv"
    return {d["key"]: d for d in _csv(p)} if p.exists() else {}


def ballot(out: Path, redo_none: bool) -> dict:
    queue = _jsonl(out / "needs-model.jsonl")
    prior = _decisions(out)
    lines = [q for q in queue if not (redo_none and prior.get(q["key"], {}).get("class_id"))]
    with open(_cdir(out) / "ballot.jsonl", "w") as fh:
        for q in lines:
            keep = {k: q[k] for k in ("key", "members", "names", "candidates")}
            fh.write(json.dumps(keep) + "\n")
    return {"keys": len(queue), "ballot": len(lines), "carried": len(queue) - len(lines)}


def _votes(cdir: Path, voter: str, allowed: dict[str, set[str]]) -> dict[str, dict]:
    p = cdir / f"votes-{voter}.csv"
    if not p.exists():
        raise SystemExit(f"missing {p}")
    out = {}
    for v in _csv(p):
        cid = (v.get("class_id") or "").strip()
        if cid and cid not in allowed.get(v["key"], set()):
            cid = ""  # outside the shortlist: never accepted
        out[v["key"]] = {**v, "class_id": cid}
    return out


def _conf(votes: list[dict]) -> float:
    vals = [float(v.get("confidence") or 0.7) for v in votes]
    return round(min(sum(vals) / len(vals) + 0.05, 0.95), 2)


def tally(out: Path, voters: list[str]) -> dict:
    cdir = _cdir(out)
    ballot_lines = _jsonl(cdir / "ballot.jsonl")
    allowed = {b["key"]: {c.split()[0] for c in b["candidates"]} for b in ballot_lines}
    votes = {v: _votes(cdir, v, allowed) for v in voters}
    decided = {k: d for k, d in _decisions(out).items() if k not in allowed}  # carried over
    rows, disputes = [], []
    stats = Counter({"agreed_class": 0, "agreed_none": 0, "disputed": 0})
    for b in ballot_lines:
        k = b["key"]
        cast = [votes[v].get(k, {"class_id": ""}) for v in voters]
        voted = [v for v in voters if k in votes[v]]
        picks = Counter(c["class_id"] for c in cast)
        top, n = picks.most_common(1)[0]
        need = 2
        if n >= need and (len(voters) == 2 or n * 2 > len(voters)):
            agree = [c for c in cast if c["class_id"] == top]
            result = top
            stats["agreed_class" if top else "agreed_none"] += 1
            conf = _conf(agree) if top else 0
            rationale = agree[0].get("rationale", "")
        else:
            result, conf, rationale = "", 0, "voters disagree: " + ", ".join(
                f"{v}={c['class_id'] or 'none'}" for v, c in zip(voters, cast, strict=True))
            stats["disputed"] += 1
            disputes.append(b)  # blind: the tie-break voter never sees earlier votes
        decided[k] = {"key": k, "class_id": result, "confidence": conf,
                      "rationale": rationale[:300],
                      "evidence": f"consensus {n}/{len(voted)} ({'+'.join(voted)})"}
        ballots = {v: c["class_id"] for v, c in zip(voters, cast, strict=True)}
        rows.append({"key": k, **ballots, "result": result})
    with open(out / "model-decisions.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=DECISION_COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(decided.values())
    with open(cdir / "consensus.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["key", *voters, "result"])
        w.writeheader()
        w.writerows(rows)
    with open(cdir / "disputes.jsonl", "w") as fh:
        for d in disputes:
            fh.write(json.dumps(d) + "\n")
    total = max(len(ballot_lines), 1)
    summary = {"voters": voters, "ballot": len(ballot_lines), **stats,
               "agreement": round((stats["agreed_class"] + stats["agreed_none"]) / total, 3)}
    (cdir / f"tally-{len(voters)}.json").write_text(json.dumps(summary, indent=1))
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["ballot", "tally"])
    ap.add_argument("--out", type=Path, required=True, help="<M>/09_etim/output")
    ap.add_argument("--redo-none", action="store_true", 
                    help="ballot only keys without a decided class")
    ap.add_argument("--voters", default="", help="comma list, 2 or 3 voters (tally)")
    a = ap.parse_args(argv)
    if a.cmd == "ballot":
        print(json.dumps(ballot(a.out, a.redo_none)))
    else:
        voters = [v for v in a.voters.split(",") if v]
        if len(voters) not in (2, 3):
            raise SystemExit("tally needs 2 or 3 voters")
        print(json.dumps(tally(a.out, voters)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
