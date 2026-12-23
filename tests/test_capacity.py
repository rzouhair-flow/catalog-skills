from catalog_skills.capacity import slots


def test_cpu_and_browser_limits() -> None:
    s = slots(cpus=14)
    assert s["max_per_kind"]["browser"] == 2 and s["max_total_jobs"] == 6
    assert slots(cpus=2)["max_per_kind"]["fetch"] == 1


def test_mix_queues_the_rest() -> None:
    s = slots(14, want={"browser": 3, "fetch": 3, "subagent": 3})
    assert s["granted"] == {"browser": 2, "fetch": 3, "subagent": 1}
    assert s["queued"] == {"browser": 1, "subagent": 2}
