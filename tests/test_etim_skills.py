"""Offline tests for ETIM classify, mapping, and sheets validators and CLI scripts."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from catalog_skills.etim_cli import run_submit_cli
from catalog_skills.validators import (
    parse_features_text,
    salvage_etim_classify,
    validate_etim_classify,
    validate_etim_mapping,
    validate_etim_sheet,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _load(name: str) -> tuple[dict, dict]:
    raw = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    ref = raw.pop("_reference_answer")
    return raw, ref


def test_etim_classify_validator_passes_reference_and_catches_errors() -> None:
    unit, ref = _load("etim_classify_unit1.json")
    assert validate_etim_classify(unit, ref).ok

    bad_class = copy.deepcopy(ref)
    bad_class["decisions"][0]["class_id"] = "EC999999"
    res = validate_etim_classify(unit, bad_class)
    assert not res.ok
    assert any("not in served candidates" in e for e in res.errors)

    overconfident_bare = copy.deepcopy(ref)
    overconfident_bare["decisions"][1]["confidence"] = 0.85
    res2 = validate_etim_classify(unit, overconfident_bare)
    assert not res2.ok
    assert any("bare-SKU" in e for e in res2.errors)


def test_salvage_abstains_on_bad_pick_and_keeps_valid_decisions() -> None:
    unit, ref = _load("etim_classify_unit1.json")
    bad = copy.deepcopy(ref)
    bad["decisions"][0]["class_id"] = "EC999999"
    bad["decisions"][1]["confidence"] = 0.85

    fixed = salvage_etim_classify(unit, bad)

    assert validate_etim_classify(unit, fixed).ok
    assert fixed["decisions"][0]["class_id"] is None
    assert fixed["decisions"][0]["what_it_is"]
    assert fixed["decisions"][1]["class_id"] == ref["decisions"][1]["class_id"]
    assert fixed["decisions"][1]["confidence"] == 0.6


def test_etim_mapping_validator_passes_reference_and_catches_errors() -> None:
    unit, ref = _load("etim_mapping_unit1.json")
    assert validate_etim_mapping(unit, ref).ok

    bad_key = copy.deepcopy(ref)
    bad_key["decisions"][0]["source_key"] = "color"  # case mismatch
    res = validate_etim_mapping(unit, bad_key)
    assert not res.ok
    assert any("does not match any served key" in e for e in res.errors)

    low_conf = copy.deepcopy(ref)
    low_conf["decisions"][0]["confidence"] = 0.72
    res2 = validate_etim_mapping(unit, low_conf)
    assert not res2.ok
    assert any("below 0.8" in e for e in res2.errors)

    missing_unit = copy.deepcopy(ref)
    missing_unit["decisions"][1]["unit_in"] = None
    res3 = validate_etim_mapping(unit, missing_unit)
    assert not res3.ok
    assert any("strict-dimension" in e for e in res3.errors)

    bad_ev = copy.deepcopy(ref)
    bad_ev["decisions"][0]["values"][0]["value_code"] = "EV999999"
    res4 = validate_etim_mapping(unit, bad_ev)
    assert not res4.ok
    assert any("not in allowed codes" in e for e in res4.errors)

    # Truncated feature allowed list permits any syntactically valid EV code.
    truncated_unit = copy.deepcopy(unit)
    truncated_unit["features"] = truncated_unit["features"].replace(
        "EV000215 Ivory", "EV000215 Ivory … (+12 more)"
    )
    specs = parse_features_text(truncated_unit["features"])
    assert specs["EF000007"].truncated
    assert validate_etim_mapping(truncated_unit, bad_ev).ok


def test_etim_sheets_validator_passes_reference_and_catches_hallucinations() -> None:
    unit, ref = _load("etim_sheets_unit1.json")
    assert validate_etim_sheet(unit, ref).ok

    bad_quote = copy.deepcopy(ref)
    bad_quote["sheets"][0]["common"][0]["quote"] = "Voltage 240 V AC"
    res = validate_etim_sheet(unit, bad_quote)
    assert not res.ok
    assert any("not found verbatim" in e for e in res.errors)

    missing_num = copy.deepcopy(ref)
    missing_num["sheets"][0]["common"][0]["number"] = 277
    res2 = validate_etim_sheet(unit, missing_num)
    assert not res2.ok
    assert any("does not appear in quote" in e for e in res2.errors)

    rider_named = copy.deepcopy(ref)
    rider_named["sheets"][0]["parts"].append(
        {"part_number": "TBR99-X", "features": []}
    )
    res3 = validate_etim_sheet(unit, rider_named)
    assert not res3.ok
    assert any("non-rider part" in e for e in res3.errors)


def test_etim_submit_cli_validate_only_returns_0_on_valid_and_2_on_invalid(tmp_path: Path) -> None:
    unit, ref = _load("etim_classify_unit1.json")
    unit_file = tmp_path / "unit.json"
    proposal_file = tmp_path / "proposal.json"
    unit_file.write_text(json.dumps(unit), encoding="utf-8")
    proposal_file.write_text(json.dumps(ref), encoding="utf-8")

    code = run_submit_cli(
        "classify",
        [
            "--unit-file",
            str(unit_file),
            "--proposal-file",
            str(proposal_file),
            "--run-dir",
            str(tmp_path / "run"),
            "--validate-only",
        ],
    )
    assert code == 0

    bad = copy.deepcopy(ref)
    bad["decisions"][0]["class_id"] = "EC000000"
    proposal_file.write_text(json.dumps(bad), encoding="utf-8")
    bad_code = run_submit_cli(
        "classify",
        [
            "--unit-file",
            str(unit_file),
            "--proposal-file",
            str(proposal_file),
            "--run-dir",
            str(tmp_path / "run"),
            "--validate-only",
        ],
    )
    assert bad_code == 2


def test_split_and_merge_chunks_restore_ids_and_clean_codes() -> None:
    from catalog_skills.etim_shortlist import merge_chunk_proposals, split_classify_unit

    unit, ref = _load("etim_classify_unit1.json")
    chunks = split_classify_unit(unit, size=1)
    assert all(c["clusters"][0]["cluster_id"] == 1 for c in chunks)

    by_real = {d["cluster_id"]: d for d in ref["decisions"]}
    proposals = []
    for chunk in chunks:
        d = dict(by_real[chunk["_id_map"]["1"]], cluster_id=1)
        if d.get("class_id"):
            d["class_id"] = f"{d['class_id']} Whatever [Group]"
        proposals.append({"decisions": [d]})

    merged, validation = merge_chunk_proposals(unit, chunks, proposals)
    assert validation.ok, validation.errors
    assert merged["decisions"] == ref["decisions"]
