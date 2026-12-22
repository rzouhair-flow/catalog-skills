import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from _tools import method_grade as grade


def test_method_pick(tmp_path, monkeypatch):
    specs = json.loads(
        Path("manufacturers/deltalight.com/03_survey/output/deltalight.com.json").read_text()
    )["extractors"]
    html = (Path(__file__).parent / "fixtures/method_article.html").read_text()
    data = grade.extract(html, specs["embedded"])
    dom = grade.extract(html, specs["http"])
    assert data["sku"] == "A 12" and not dom["sku"]
    assert grade.equal(dom["specs"], [["weight", "1000g"]], "specs", "")
    assert not grade.equal(dom["specs"], [["weight", "100g"]], "specs", "")
    url = "https://deltalight.com/en/products/a/b/c"
    assert grade.equal(
        dom["spec_sheet"], "https://deltalight.com/asset/file/example", "spec_sheet", url
    )

    @contextmanager
    def session(method, recipe):
        def read(u, combined=False, reference=False):
            if reference:
                return dom
            return {"embedded": data, "http": dom}

        yield read, []

    monkeypatch.setattr(grade, "session", session)
    monkeypatch.setattr(grade, "workers", lambda *_: 1)
    recipe = {
        "method": {
            f: {"method": "embedded" if f == "sku" else "http", "cost": {}} for f in grade.FIELDS
        }
    }
    pb = {"variants": [{"name": "article", "fields": {}}]}
    dest = tmp_path / "caaa.json"
    grade.replay(recipe, [url], dest, False, pb)
    assert json.loads(dest.read_text())["results"][0]["fields"]["sku"] == ["A 12"]
    with pytest.raises(SystemExit, match="drift"):
        grade.replay(recipe, [url] * 50, tmp_path / "caaj.json", True, pb)
    assert "sku" in (tmp_path / "drift.md").read_text()


def test_sources():
    html = """<script id="__NEXT_DATA__">{"items":[{"sku":"A"}]}</script>
    <script>window.__NUXT__ = {"text":"hello"};</script>
    <script type="application/ld+json">{"name":"product"}</script><a href="/x.pdf"></a>"""
    result = grade.extract(
        html,
        {
            "sku": {"css": "#__NEXT_DATA__", "path": "items.*.sku"},
            "description": {"css": "script", "prefix": r"__NUXT__\s*=\s*", "path": "text"},
            "name": {"css": "script[type='application/ld+json']", "path": "name"},
            "documents": {"xpath": "//a/@href", "pattern": "pdf"},
            "image": {"call": "/api", "path": "0.link"},
        },
        {"https://example.com/api": [{"link": "printed"}]},
    )
    assert result == {
        "sku": "A",
        "description": "hello",
        "name": "product",
        "documents": ["/x.pdf"],
        "image": "printed",
        "spec_sheet": "",
        "specs": [],
    }


def test_lock(tmp_path):
    r = tmp_path / "03_survey/output/example.com.json"
    r.parent.mkdir(parents=True)
    key = tmp_path / "answer-key.jsonl"
    key.write_text("key")
    r.write_text('{"domain":"example.com","method":{}}')
    with pytest.raises(SystemExit):
        grade.checked(r)
    grade.seal(tmp_path, r, "model", {})
    assert grade.checked(r)["domain"] == "example.com"
    key.write_text("new")
    with pytest.raises(SystemExit):
        grade.checked(r)
    key.write_text("key")
    grade.stale(r)
    with pytest.raises(SystemExit):
        grade.checked(r)


def test_votes():
    from _tools.method_pick import vote

    def ballot(sku):
        return [
            dict.fromkeys(grade.FIELDS, "")
            | {"url": "https://example.com", "sku": sku, "specs": []}
        ]

    votes = {"first": ballot("A"), "second": ballot("B")}
    assert vote(votes)[0][0]["human"] == ["sku"]
    key, counts = vote(votes | {"third": ballot("b")})
    assert key[0]["sku"] == "B"
    assert counts == {"first": 5, "second": 6, "third": 6}
    assert vote(votes | {"third": ballot("C")})[0][0]["human"] == ["sku"]


def test_stop_on_block(tmp_path, monkeypatch):
    from _tools import method_pick

    calls = []

    def blocked(d, m):
        calls.append(m)
        raise ValueError("403")

    monkeypatch.setattr(method_pick, "read", blocked)
    assert method_pick.collect(tmp_path) == "site hold"
    assert calls == method_pick.MODELS[:1]


def test_recipe_change(tmp_path):
    r = tmp_path / "03_survey/output/example.com.json"
    r.parent.mkdir(parents=True)
    (tmp_path / "answer-key.jsonl").write_text("key")
    r.write_text('{"domain":"example.com","method":{}}')
    grade.seal(tmp_path, r, "model", {})
    r.write_text(r.read_text() + " ")
    with pytest.raises(SystemExit, match="stale"):
        grade.checked(r)


def test_host_drift_hold(tmp_path, monkeypatch):
    r = tmp_path / "03_survey/output/example.com.json"
    r.parent.mkdir(parents=True)
    (tmp_path / "answer-key.jsonl").write_text("key")
    r.write_text('{"domain":"example.com","method":{}}')
    grade.seal(tmp_path, r, "model", {})
    c = tmp_path / "chunk"
    checks = []

    def replay(recipe, urls, o, check_drift, pb):
        checks.append(check_drift)
        if check_drift:
            (o.parent / "drift.md").write_text("hold")
            raise SystemExit("drift")

    monkeypatch.setattr(grade, "replay", replay)
    for i, size in enumerate([50] * 9 + [49, 1]):
        c.write_text("url\n" * size)
        if i == 10:
            with pytest.raises(SystemExit, match="drift"):
                grade.chunk(r, c, tmp_path / "last.json", r)
        else:
            grade.chunk(r, c, tmp_path / f"{i}.json", r)
    assert checks == [False] * 10 + [True]
    with pytest.raises(SystemExit, match="stale"):
        grade.checked(r)


def test_parallel_single_winner(tmp_path, monkeypatch):
    from threading import Barrier

    barrier = Barrier(6)
    urls = [f"https://example.org/{i}" for i in range(12)]
    (tmp_path / "sample.txt").write_text("\n".join(urls))
    row = dict.fromkeys(grade.FIELDS, "") | {"specs": [], "sku": "A", "description": "test"}

    def collect(d):
        barrier.wait(timeout=5)
        (d / "answer-key.jsonl").write_text(
            "\n".join(json.dumps(row | {"url": u, "human": []}) for u in urls)
        )
        return "reader"

    @contextmanager
    def session(method, recipe):
        barrier.wait(timeout=5)
        data = dict(row)
        if method == "embedded":
            data["sku"] = ""
        if method == "http":
            data["description"] = ""
        yield lambda url: data, [10]

    monkeypatch.setattr(grade, "session", session)
    monkeypatch.setenv("CATALOG_HTTP_PROXY", "test")
    recipe = {"needed": ["sku", "description"], "extractors": {"http": {}}}
    r = tmp_path / "recipe.json"
    r.write_text(json.dumps(recipe))
    model, out = grade.grade(tmp_path, recipe, collect)
    assert model == "reader"
    grade.publish(tmp_path, r, out)
    assert {v["method"] for v in json.loads(r.read_text())["method"].values()} == {"headless"}
