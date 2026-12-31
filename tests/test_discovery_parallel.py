import threading
from unittest.mock import patch

import httpx
import pytest
from _tools.discovery import process, routes
from _tools.discovery.inventory import Client, Hold


def test_parallel_pages_and_docs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    a = Client("example.org")
    a.o = tmp_path
    barrier = threading.Barrier(3, timeout=2)
    urls = [f"https://example.org/{i}" for i in range(3)]
    rows, sheets = {}, {}

    def fetch(url):
        barrier.wait()
        return url, b"<title>Widget</title>"

    def pdf(client, url):
        barrier.wait()
        return {"text": url}

    with (
        patch.object(a, "fetch", fetch),
        patch.object(process, "extract", lambda u, _: {"fields": {"spec_sheet": u + ".pdf"}}),
        patch.object(process, "pdf", pdf),
    ):
        assert process.scan(a, urls, rows) == []
        assert process.documents(a, rows, sheets) == []
    assert all(sheets[u + ".pdf"]["text"] == u + ".pdf" for u in urls)
    a.c.close()


def test_retry_only_increases_timeout_on_failure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    a = Client("example.org")
    a.o = tmp_path
    assert a.gap == 0
    with patch.object(a, "_fetch", side_effect=[httpx.ReadTimeout("slow"), "ok"]) as fetch:
        original = a.timeout
        assert a.fetch("https://example.org/") == "ok"
        assert a.timeout > original and fetch.call_count == 2
    a.c.close()


@pytest.mark.parametrize("status,headers", [(429, {}), (503, {"Retry-After": "30"})])
def test_stop_new_work_on_rate_limit(status, headers, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    a = Client("example.org")
    a.o = tmp_path
    u = "https://example.org/a"
    response = httpx.Response(status, headers=headers, request=httpx.Request("GET", u))
    with patch("socket.getaddrinfo", return_value=[]), patch.object(a.c, "stream") as stream:
        stream.return_value.__enter__.return_value = response
        for url in [u, u + "2"]:
            with pytest.raises(Hold):
                a.fetch(url)
        assert stream.call_count == 1
        assert routes.held(tmp_path, {})
    a.c.close()


def test_denied_url_isolated(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    o = process.out("example.org")
    o.mkdir(parents=True)
    (o / "requests.log").write_text("1 403 https://example.org/private \n")
    (o / "robots.txt").write_text("User-agent: *\nDisallow: /\nCrawl-delay: 20\n")
    a = Client("example.org")
    assert not routes.held(o, {})
    assert not a.allowed("https://example.org/private")
    assert a.allowed("https://example.org/public")
    assert a.gap == 0
    a.c.close()


def test_legacy_hold_releases_only_unaffected_pages(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    o = process.out("example.org")
    o.mkdir(parents=True)
    process.save(o / "access-hold.json", {"reason": "denied 403"})
    process.save(o / "discovery-state.json", {"stage": "access hold"})
    (o / "requests.log").write_text("1 403 https://example.org/private \n")
    process.restore_false_hold(o)
    assert not process.held(o)
    assert process.read(o / "discovery-state.json")["stage"] == "repair queued"
    a = Client("example.org")
    assert not a.allowed("https://example.org/private")
    assert a.allowed("https://example.org/public")
    a.c.close()


def test_legacy_rate_evidence_preserved(tmp_path):
    process.save(tmp_path / "access-hold.json", {"reason": "challenge"})
    (tmp_path / "requests.log").write_text("1 503 https://example.org/a 30\n")
    process.restore_false_hold(tmp_path)
    assert process.held(tmp_path)


@pytest.mark.parametrize(
    "status,header,released", [(403, "", True), (429, "", False), (403, "10", False)]
)
def test_old_ambiguous_denial_requires_no_rate_signal(tmp_path, status, header, released):
    import json

    evidence = json.dumps({"reason": "rate or challenge", "stage": "access hold"})
    for name in ("discovery-state.json", "inventory.json", "access-hold.json"):
        (tmp_path / name).write_text(evidence)
    (tmp_path / "requests.log").write_text(f"1 {status} https://example.org/p {header}\n")
    process.restore_false_hold(tmp_path)
    assert process.held(tmp_path) is not released
    if released:
        assert (tmp_path / "denied-resources.log").read_text().strip() == "https://example.org/p"
