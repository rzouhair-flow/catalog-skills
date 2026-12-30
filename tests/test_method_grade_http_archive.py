import hashlib
import json
from pathlib import Path

import pytest

from _tools import method_grade as grade


def test_http_archive_has_exact_scope_and_never_builds_opener(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(grade, "budget", lambda: None)
    monkeypatch.setattr(grade, "build_opener", lambda *_: pytest.fail("network opener"))
    cache = Path("runs/_cache/spec-resolve")
    cache.mkdir(parents=True)
    url = "http://example.com/index.php?route=product&product_id=2"
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    (cache / f"{key}.html").write_text("<h1>Archived product</h1>")
    meta = cache / f"{key}.meta.json"
    meta.write_text(json.dumps({"url": url, "status": 200, "type": "text/html"}))
    recipe = {
        "domain": "example.com",
        "cache_only": True,
        "cache_origin": "http://example.com",
        "article_path": r"/index\.php",
        "article_query": r"route=product&product_id=[0-9]+",
        "extractors": {"http": {"name": {"css": "h1"}}},
    }

    with grade.session("http", recipe) as (read, total):
        assert read(url)["name"] == "Archived product"
        assert total == [0]
        for other in [url.replace("example.com", "x.example.com"), url + "#item",
                      url.replace("/index.php", "/other.php"),
                      url.replace("route=product", "route=list"),
                      url.replace("example.com", "example.com:8080")]:
            with pytest.raises(SystemExit, match="map non-article"):
                read(other)
        with pytest.raises(SystemExit, match="missing cached HTML"):
            read(url.replace("product_id=2", "product_id=3"))
        meta.write_text(json.dumps({"url": url + "0", "status": 200, "type": "text/html"}))
        with pytest.raises(SystemExit, match="invalid cached HTML"):
            read(url)

    with pytest.raises(SystemExit, match="invalid offline HTTP source scope"):
        with grade.session("http", recipe | {"cache_only": False}):
            pytest.fail("offline HTTP recipe entered a live session")
    with pytest.raises(SystemExit, match="cannot qualify a browser method"):
        with grade.session("headed", recipe):
            pytest.fail("offline HTTP recipe entered a browser session")


def test_cache_only_drift_reads_reference_without_browser(tmp_path, monkeypatch):
    from contextlib import contextmanager

    from catalog_skills import site_playbook

    page = {"sku": "verified", "name": "Cached product"}

    @contextmanager
    def session(method, recipe):
        assert method in ("embedded", "http")

        def read(url, combined=False, reference=False):
            if reference:
                assert method == "http"
                return page
            assert combined and method == "embedded"
            return {"http": page}

        yield read, [0]

    async def playbook(_pb, urls, _cache, _delay, *, cache_only):
        assert cache_only
        return {"report": {"unmatched_pages": 0},
                "results": [{"url": urls[0], "variant": "product", "fields": {}}]}

    monkeypatch.setattr(grade, "session", session)
    monkeypatch.setattr(grade, "workers", lambda *_: 1)
    monkeypatch.setattr(site_playbook, "check_html_only", playbook)
    monkeypatch.setattr(site_playbook, "report", lambda *_: {})
    monkeypatch.setattr(site_playbook, "_write_out", lambda rows, path, _: path.write_text(json.dumps(rows)))
    grade.replay(
        {"cache_only": True, "needed": ["sku"], "method": {"sku": {"method": "http", "cost": {}}}},
        ["http://example.com/product"],
        tmp_path / "chunk.json",
        True,
        {},
    )
    chunk = json.loads((tmp_path / "chunk.json").read_text())
    assert chunk["results"][0]["fields"]["sku"] == ["verified"]
