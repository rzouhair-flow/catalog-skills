import pytest


@pytest.fixture(autouse=True)
def _no_local_proxy(monkeypatch, tmp_path):
    """Tests never see the developer's saved proxy (runs/_cache/proxy.json) or env proxies."""
    import catalog_skills.domain_memory as dm
    monkeypatch.setattr(dm, "DEFAULT_PROXY_CONFIG_PATH", tmp_path / "proxy.json")
    for k in ("CATALOG_HTTP_PROXY", "HTTPS_PROXY"):
        monkeypatch.delenv(k, raising=False)
