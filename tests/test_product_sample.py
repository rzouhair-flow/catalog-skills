from unittest.mock import AsyncMock

import pytest
from _tools import discovery_report

from catalog_skills import site_scrape
from catalog_skills.product_sample import product_sample


@pytest.mark.parametrize("count,size", [(0, 0), (1, 1), (10, 1), (11, 2), (901, 91), (3000, 200)])
def test_inventory_size_and_order(count, size):
    urls = [f"https://example.org/p/{i}" for i in range(count)]
    selected = product_sample(urls)
    assert len(set(selected)) == size
    assert selected == product_sample(reversed(urls * 2))


def test_sample_evidence(tmp_path):
    assert "products.txt" in discovery_report.check(tmp_path)
    (tmp_path / "products.txt").write_text("https://example.org/p\n")
    selected = discovery_report.sample(tmp_path)
    image = {
        "field": "image",
        "source": "page",
        "found": "0",
        "sampled": "1",
        "example": "",
        "evidence_url": selected[0],
        "verdict": "never",
        "reason": "checked gallery",
    }
    assert not discovery_report.validate(image, selected)
    assert discovery_report.validate(dict(image, sampled="20"), selected)
    assert discovery_report.validate(dict(image, evidence_url="https://other.org"), selected)
    (tmp_path / "products.txt").write_text("https://example.org/new\n")
    assert "stale sample.txt" in discovery_report.check(tmp_path)


def test_pilot_samples_after_discovery(monkeypatch, tmp_path):
    urls = [f"https://example.org/p/{i}" for i in range(501)]
    found = {
        "origin": "https://example.org",
        "source": "sitemap",
        "filter": "product_path",
        "crawl_delay": 0,
        "urls": urls,
    }
    discover = AsyncMock(return_value=found)
    fetch = AsyncMock(return_value=[])
    monkeypatch.setattr(site_scrape, "discover_product_urls", discover)
    monkeypatch.setattr(site_scrape, "fetch_and_extract_pages", fetch)
    assert site_scrape.run_scrape_cli(["--url", found["origin"], "--run-dir", str(tmp_path)]) == 0
    assert discover.await_args.kwargs["max_urls"] >= len(urls)
    assert fetch.await_args.args[0] == product_sample(urls)
