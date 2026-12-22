"""Select a model from comparable quality and cost measurements without calling one."""

import argparse
import json
import math
from pathlib import Path

DETERMINISTIC = {"catalog-gather", "catalog-scrape", "example-import", "spec-resolve"}


def _valid_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def choose_model(task, results=(), *, available=(), min_agreement=0.9, max_quality_gap=0.05):
    if task in DETERMINISTIC:
        return {"task": task, "mode": "deterministic", "model": None, "cost_usd": 0}
    comparisons = []
    fixtures = set()
    for result in results:
        model = result.get("model")
        if (
            result.get("mode") not in {"live", "reviewed-pilot"}
            or result.get("escalate_model")
            or not model
            or (available and model not in available)
        ):
            continue
        units = [unit for unit in result["details"] if unit.get("skill") == task]
        if units:
            fixtures.update(unit["fixture"] for unit in units)
            comparisons.append((model, units))

    qualified = []
    for model, units in comparisons:
        if len(units) != len(fixtures) or {unit["fixture"] for unit in units} != fixtures:
            continue
        agreements = [unit.get("agreement") for unit in units]
        costs = [unit.get("cost_usd") for unit in units]
        if not all(unit.get("valid") is True for unit in units):
            continue
        if not all(_valid_number(score) and 0 <= score <= 1 for score in agreements):
            continue
        if not all(_valid_number(cost) and cost >= 0 for cost in costs):
            continue
        agreement = math.fsum(agreements) / len(units)
        if agreement >= min_agreement:
            item = {"model": model, "agreement": agreement, "cost_usd": math.fsum(costs)}
            accepted = [unit.get("accepted") for unit in units]
            if all(_valid_number(a) and a >= 0 for a in accepted):
                # A cheap model that rarely finds anything is expensive: rank by what each
                # ACCEPTED result cost, not by what a call cost.
                total = math.fsum(accepted)
                item["cost_per_accepted_usd"] = item["cost_usd"] / total if total else math.inf
            qualified.append(item)

    if not qualified:
        return {
            "task": task,
            "mode": "unbenchmarked",
            "model": None,
            "reason": "No comparable run passed validation, quality, and complete cost checks.",
        }
    best_agreement = max(item["agreement"] for item in qualified)
    selected = min(
        (
            item
            for item in qualified
            if item["agreement"] + max_quality_gap >= best_agreement - 1e-12
        ),
        key=lambda item: (item.get("cost_per_accepted_usd", item["cost_usd"]),
                          item["cost_usd"], -item["agreement"], item["model"]),
    )
    return {
        "task": task,
        "mode": "benchmarked",
        **selected,
        "benchmark_units": len(fixtures),
        "best_agreement": best_agreement,
        "reason": "Lowest measured cost per accepted result (else total cost) within the "
                  "quality tolerance.",
    }


def pilot_gate(pilot, *, min_yield=0.25, max_tokens_per_accepted=30_000):
    """Scale a model task only after a pilot batch earns it. `pilot`: {"task", "model",
    "items", "accepted", "tokens"}: items tried, results that passed the code checks, total
    tokens of the batch (subagent usage included). Returns go/stop with the numbers."""
    items, accepted, tokens = (pilot.get(k) for k in ("items", "accepted", "tokens"))
    if not all(_valid_number(v) and v >= 0 for v in (items, accepted, tokens)) or not items:
        return {"decision": "stop", "reason": "pilot needs items > 0, accepted and tokens"}
    yield_ = accepted / items
    per = tokens / accepted if accepted else math.inf
    ok = yield_ >= min_yield and per <= max_tokens_per_accepted
    return {"task": pilot.get("task"), "model": pilot.get("model"),
            "decision": "go" if ok else "stop", "yield": round(yield_, 3),
            "tokens_per_accepted": None if math.isinf(per) else round(per),
            "bars": {"min_yield": min_yield, "max_tokens_per_accepted": max_tokens_per_accepted},
            "reason": "pilot cleared both bars" if ok else
                      "below the yield bar or above the cost bar: stop, change the approach"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", default="")
    parser.add_argument("--report", type=Path, help="Saved model evaluation or reviewed pilot JSON")
    parser.add_argument("--available-model", action="append", default=[])
    parser.add_argument("--pilot", type=Path, help="Pilot batch JSON: gate scaling instead")
    args = parser.parse_args()
    if args.pilot:
        print(json.dumps(pilot_gate(json.loads(args.pilot.read_text(encoding="utf-8")))))
        return
    report = json.loads(args.report.read_text(encoding="utf-8")) if args.report else []
    print(json.dumps(choose_model(args.task, report, available=args.available_model)))


if __name__ == "__main__":
    main()
