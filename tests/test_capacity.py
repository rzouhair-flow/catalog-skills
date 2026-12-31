import pytest

from catalog_skills.capacity import slots


def test_grant_requested_mix_even_on_small_machine():
    want = {"browser": 120, "fetch": 200, "subagent": 9, "pdf": 10}
    report = slots(1, want)
    assert report["max_total_jobs"] is None
    assert report["granted"] == want
    assert report["queued"] == {}


def test_negative_jobs_rejected():
    with pytest.raises(ValueError):
        slots(1, {"browser": -1})
