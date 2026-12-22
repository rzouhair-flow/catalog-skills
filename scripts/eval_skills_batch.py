#!/usr/bin/env python3
"""Evaluate `.agents/skills/` quality, token usage, and USD cost on recorded fixtures.

Supports:
  --offline-mock   Run completely offline against reference answers to verify
                   skill discovery, lean_view hydration, validators, and table output.
  --models M1,M2   Run live stateless OpenRouter calls comparing multiple models
                   (requires CATALOG_PLANNER_API_KEY; never mutates Catalog).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

from catalog_skills.eval_runner import StatelessSkillCaller
from catalog_skills.model_choice import choose_model
from catalog_skills.registry import default_skills_dir, discover_skills, load_skill_body
from catalog_skills.store import RunStore
from catalog_skills.validators import (
    ValidationResult,
    validate_etim_classify,
    validate_etim_mapping,
    validate_etim_sheet,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FIXTURES_DIR = REPO_ROOT / "tests" / "fixtures"

_FIXTURE_SPECS = [
    ("etim-classify", "etim_classify_unit1.json", validate_etim_classify),
    ("etim-classify", "etim_classify_unit2_lean.json", validate_etim_classify),
    ("etim-mapping", "etim_mapping_unit1.json", validate_etim_mapping),
    ("etim-sheets", "etim_sheets_unit1.json", validate_etim_sheet),
]


def _agreement_score(skill: str, proposal: dict[str, Any], reference: dict[str, Any]) -> float:
    """Compute exact field-level agreement against the recorded reference answer."""
    if skill == "etim-classify":
        ref_map = {d["cluster_id"]: d["class_id"] for d in reference.get("decisions", [])}
        got_map = {d.get("cluster_id"): d.get("class_id") for d in proposal.get("decisions", [])}
        if not ref_map:
            return 1.0
        hits = sum(1 for cid, expected in ref_map.items() if got_map.get(cid) == expected)
        return hits / len(ref_map)
    if skill == "etim-mapping":
        ref_map = {d["source_key"]: d["feature_id"] for d in reference.get("decisions", [])}
        got_map = {d.get("source_key"): d.get("feature_id") for d in proposal.get("decisions", [])}
        if not ref_map:
            return 1.0
        hits = sum(1 for k, expected in ref_map.items() if got_map.get(k) == expected)
        return hits / len(ref_map)
    if skill == "etim-sheets":
        ref_sheets = {s["document_id"]: s for s in reference.get("sheets", [])}
        got_sheets = {s.get("document_id"): s for s in proposal.get("sheets", [])}
        total = hits = 0
        for doc_id, ref_s in ref_sheets.items():
            got_s = got_sheets.get(doc_id) or {}
            total += 1
            if (got_s.get("sheet_check") or {}).get("verdict") == ref_s["sheet_check"]["verdict"]:
                hits += 1
            ref_common = {item["feature_id"] for item in ref_s.get("common", [])}
            got_common = {item.get("feature_id") for item in got_s.get("common", [])}
            for fid in ref_common:
                total += 1
                if fid in got_common:
                    hits += 1
        return (hits / total) if total else 1.0
    return 0.0


async def _evaluate_model(
    model: str,
    fixtures_dir: Path,
    skills_dir: Path,
    *,
    offline_mock: bool,
    escalate_model: str | None = None,
) -> dict[str, Any]:
    discovered = discover_skills(skills_dir)
    if not discovered:
        raise RuntimeError(f"No skills found in {skills_dir}")

    with tempfile.TemporaryDirectory(prefix="skills-eval-") as tmp:
        store = RunStore(Path(tmp))
        passed_units = 0
        agreements: list[float] = []
        total_in = total_cached = total_out = total_retries = 0
        total_cost = 0.0
        priced_units = 0
        details: list[dict[str, Any]] = []

        caller = (
            None
            if offline_mock
            else StatelessSkillCaller(model=model, escalate_model=escalate_model)
        )
        try:
            for skill_name, filename, validator in _FIXTURE_SPECS:
                raw = json.loads((fixtures_dir / filename).read_text(encoding="utf-8"))
                reference = raw.pop("_reference_answer", {})
                hydrated = store.hydrate_etim_unit(raw)
                body = load_skill_body(skill_name, skills_dir)

                if offline_mock:
                    proposal = reference
                    verdict: ValidationResult = validator(hydrated, proposal)
                    retries = 0
                    in_t = len(body) // 4 + len(json.dumps(hydrated)) // 4
                    out_t = len(json.dumps(proposal)) // 4
                    c_t = 0
                    cost = 0.0
                else:
                    assert caller is not None
                    res = await caller.decide_with_retry(
                        skill_body=body,
                        unit=hydrated,
                        validate_fn=validator,
                    )
                    proposal = res.proposal
                    verdict = res.validation
                    retries = res.retries
                    in_t, c_t, out_t = res.input_tokens, res.cached_tokens, res.output_tokens
                    cost = res.cost_usd

                agree = _agreement_score(skill_name, proposal, reference)
                agreements.append(agree)
                if verdict.ok:
                    passed_units += 1
                total_in += in_t
                total_cached += c_t
                total_out += out_t
                total_retries += retries
                if isinstance(cost, (int, float)):
                    total_cost += cost
                    priced_units += 1
                details.append({
                    "fixture": filename,
                    "skill": skill_name,
                    "valid": verdict.ok,
                    "errors": verdict.errors,
                    "agreement": agree,
                    "cost_usd": cost,
                    "retries": retries,
                    "input_tokens": in_t,
                    "output_tokens": out_t,
                })
        finally:
            if caller is not None:
                await caller.__aexit__(None, None, None)

    avg_agree = sum(agreements) / len(agreements) if agreements else 0.0
    # Compare stateless O(N) input tokens vs quadratic multi-turn accumulation over N units.
    n = len(_FIXTURE_SPECS)
    avg_unit_tokens = (total_in / n) if n else 0
    accumulated_est = int(avg_unit_tokens * n * (n + 1) / 2)
    return {
        "model": model,
        "mode": "offline-mock" if offline_mock else "live",
        "escalate_model": escalate_model,
        "units": n,
        "validator_pass_rate": round(passed_units / n, 3) if n else 0.0,
        "agreement_rate": round(avg_agree, 3),
        "retries": total_retries,
        "input_tokens": total_in,
        "cached_tokens": total_cached,
        "output_tokens": total_out,
        "multi_turn_est_input_tokens": accumulated_est,
        "cost_usd": round(total_cost, 6) if priced_units == n else None,
        "details": details,
    }


def _render_markdown(results: list[dict[str, Any]]) -> str:
    lines = [
        "| Model | Units | Validator Pass | Ref Agreement | Retries "
        "| Input Tokens (Stateless vs Multi-Turn Est) | Output Tokens | Cost (USD) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in results:
        cost_str = f"${r['cost_usd']:.5f}" if isinstance(r["cost_usd"], (int, float)) else "n/a"
        lines.append(
            f"| `{r['model']}` | {r['units']} | {r['validator_pass_rate']*100:.1f}% | "
            f"{r['agreement_rate']*100:.1f}% | {r['retries']} | "
            f"{r['input_tokens']:,} vs ~{r['multi_turn_est_input_tokens']:,} | "
            f"{r['output_tokens']:,} | {cost_str} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--models",
        default="google/gemini-3.1-flash-lite,anthropic/claude-sonnet-4.6",
        help="Comma-separated model IDs to compare",
    )
    parser.add_argument("--escalate-model", default=None, help="Optional retry escalation model")
    parser.add_argument("--fixtures-dir", type=Path, default=DEFAULT_FIXTURES_DIR)
    parser.add_argument("--skills-dir", type=Path, default=default_skills_dir(REPO_ROOT))
    parser.add_argument(
        "--offline-mock", action="store_true", help="Run offline using fixture references"
    )
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON report path")
    args = parser.parse_args(argv)

    models = ["offline-mock"] if args.offline_mock else [
        m.strip() for m in args.models.split(",") if m.strip()
    ]

    async def _run_all() -> list[dict[str, Any]]:
        out = []
        for model in models:
            out.append(
                await _evaluate_model(
                    model,
                    args.fixtures_dir,
                    args.skills_dir,
                    offline_mock=args.offline_mock,
                    escalate_model=args.escalate_model,
                )
            )
        return out

    results = asyncio.run(_run_all())
    print(_render_markdown(results))
    if not args.offline_mock:
        for skill_name in dict.fromkeys(spec[0] for spec in _FIXTURE_SPECS):
            print(json.dumps(choose_model(skill_name, results)))
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    if any(r["validator_pass_rate"] < 1.0 for r in results) and args.offline_mock:
        print("Offline mock failed validator checks", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
