from catalog_skills.model_choice import choose_model


def _pilot(model, agreement, cost, *, mode="live", valid=True, second=True):
    detail = {"skill": "etim-classify", "valid": valid, "agreement": agreement, "cost_usd": cost}
    fixtures = ["easy", "ambiguous"] if second else ["easy"]
    return {
        "model": model,
        "mode": mode,
        "details": [{**detail, "fixture": fixture} for fixture in fixtures],
    }


def test_chooses_least_expensive_model_within_quality_tolerance():
    report = [
        _pilot("premium", 0.99, 0.20),
        _pilot("balanced", 0.94, 0.06),
        _pilot("too-inaccurate", 0.91, 0.02),
        _pilot("invalid", 1.0, 0.01, valid=False),
        _pilot("unpriced", 1.0, None),
        _pilot("incomplete", 1.0, 0.005, second=False),
        _pilot("mock", 1.0, 0, mode="offline-mock"),
        {**_pilot("mixed", 1.0, 0.01), "escalate_model": "premium"},
    ]
    selection = choose_model("etim-classify", report)
    assert selection["model"] == "balanced"
    assert selection["cost_usd"] == 0.12
    assert selection["benchmark_units"] == 2
    assert choose_model("etim-classify", report, available=["premium"])["model"] == "premium"


def test_preserves_deterministic_path_and_exposes_unmeasured_work():
    mock = _pilot("mock", 1.0, 0, mode="offline-mock")
    assert choose_model("etim-classify", [mock])["mode"] == "unbenchmarked"
    assert choose_model("etim-classify", [_pilot("under-floor", 0.89, 0.001)])["model"] is None
    assert choose_model("catalog-scrape", [mock]) == {
        "task": "catalog-scrape",
        "mode": "deterministic",
        "model": None,
        "cost_usd": 0,
    }


def test_cheaper_per_accepted_result_wins_over_cheaper_per_call() -> None:
    from catalog_skills.model_choice import choose_model

    def run(model, cost, accepted):
        return {"model": model, "mode": "reviewed-pilot", "details": [
            {"skill": "page-transcribe", "fixture": "f1", "valid": True, "agreement": 1.0,
             "cost_usd": cost, "accepted": accepted}]}
    picked = choose_model("page-transcribe", [run("cheap", 1.0, 1), run("mid", 2.0, 8)])
    assert picked["model"] == "mid" and picked["cost_per_accepted_usd"] == 0.25


def test_pilot_gate_stops_low_yield_and_costly_batches() -> None:
    from catalog_skills.model_choice import pilot_gate
    assert pilot_gate({"items": 24, "accepted": 9, "tokens": 241_787})["decision"] == "go"
    assert pilot_gate({"items": 24, "accepted": 2, "tokens": 241_787})["decision"] == "stop"
    assert pilot_gate({"items": 24, "accepted": 0, "tokens": 1})["decision"] == "stop"
    assert pilot_gate({"items": 0, "accepted": 0, "tokens": 0})["decision"] == "stop"
