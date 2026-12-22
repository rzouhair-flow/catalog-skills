from catalog_skills.capacity import slots


def test_reserve_caps_and_browser_limit() -> None:
    s = slots(available_gb=16, total_gb=36, cpus=14)
    assert s["reserve_gb"] == 9.0 and s["budget_gb"] == 7.0
    assert s["max_per_kind"]["browser"] == 2 and s["max_total_jobs"] == 6


def test_low_memory_gives_nothing_and_mix_queues_the_rest() -> None:
    assert slots(5, 36, 14)["max_per_kind"]["fetch"] == 0
    s = slots(16, 36, 14, want={"browser": 3, "fetch": 3, "subagent": 3})
    assert s["granted"] == {"browser": 2, "fetch": 3, "subagent": 1}
    assert s["queued"] == {"browser": 1, "subagent": 2}
