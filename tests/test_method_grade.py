import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from _tools import method_grade as grade


def test_method_pick(tmp_path, monkeypatch):
    specs = {
        "embedded": {"sku": {"css": "[data-props]", "attr": "data-props", "path": "product.sku"}},
        "http": {
            "exclude": ".d-none",
            "name": {"css": "h1"},
            "spec_sheet": {"css": "a[data-ga-type=spec_sheet]", "attr": "href"},
            "specs": {"css": "tr", "pair": [".compare-property", ".compare-column"]},
        },
    }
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
    def session(method, recipe, **kwargs):
        def read(u, combined=False, reference=False):
            if reference:
                return dom
            return {"embedded": data, "http": dom}

        yield read, []

    monkeypatch.setattr(grade, "session", session)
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


def test_cache_only_method_has_no_network_fallback(tmp_path, monkeypatch):
    import hashlib

    monkeypatch.chdir(tmp_path)
    cache = Path("runs/_cache/spec-resolve")
    cache.mkdir(parents=True)
    url = "https://example.com/p/1"
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    (cache / f"{key}.html").write_text("<h1>Cached product</h1>")
    (cache / f"{key}.meta.json").write_text('{"status": 200, "type": "text/html"}')
    recipe = {"domain": "example.com", "cache_only": True,
              "extractors": {"http": {"name": {"css": "h1"}}}}

    with grade.session("http", recipe) as (read, total):
        assert read(url)["name"] == "Cached product"
        assert total == [0]
        with pytest.raises(SystemExit, match="missing cached HTML"):
            read("https://example.com/p/2")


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
    assert sorted(calls) == sorted(method_pick.MODELS)


def test_two_independent_readers_hold_disagreement(tmp_path, monkeypatch):
    from _tools import method_pick

    readers = {"claude-opus-5-5": "A", "gpt-6.2-sol": "B"}
    used = []

    def read(_, model):
        used.append(model)
        row = dict.fromkeys(grade.FIELDS, "") | {"sku": readers[model], "specs": []}
        return [row | {"url": f"https://example.com/p/{i}"} for i in range(12)]

    monkeypatch.setattr(method_pick, "read", read)
    monkeypatch.setattr(method_pick.time, "sleep", lambda _: None)
    assert method_pick.collect(tmp_path) == "human review"
    assert used == list(readers)
    rows = [json.loads(line) for line in (tmp_path / "answer-key.jsonl").read_text().splitlines()]
    assert len(rows) == 12
    assert all(row["human"] == ["sku"] for row in rows)


def test_cached_sample_hands_readers_source_data_only(tmp_path, monkeypatch):
    from _tools import method_pick

    sample = [f"https://example.com/p/{i}" for i in range(12)]
    (tmp_path / "sample.txt").write_text("\n".join(sample))
    monkeypatch.setattr(grade, "cached_html", lambda url:
                        f'<main><h1 nonce="fixture">{url}</h1><input type="hidden" value="discard"></main>')

    method_pick.prepare_snapshots(tmp_path)

    rows = [json.loads(line) for line in (tmp_path / "snapshot-input.txt").read_text().splitlines()]
    assert [r["url"] for r in rows] == sample
    assert all(set(row) == {"url", "metadata", "body"} and row["url"] in row["body"] for row in rows)
    assert all("nonce=" not in row["body"] and "discard" not in row["body"] for row in rows)


def test_cached_supplement_must_match_sample_without_answer_fields(tmp_path, monkeypatch):
    from _tools import method_pick

    sample = [f"https://example.com/p/{i}" for i in range(12)]
    (tmp_path / "sample.txt").write_text("\n".join(sample))
    monkeypatch.setattr(grade, "cached_html", lambda _: "<main>Product</main>")
    supplement = tmp_path / "source.jsonl"
    rows = [{"page_url": url, "rendered_text": "Model choices"} for url in sample]
    rows[0]["excluded_unmatched_response_urls"] = ["https://example.com/other"]
    supplement.write_text("\n".join(json.dumps(row) for row in rows))

    method_pick.prepare_snapshots(tmp_path, supplement)
    first = json.loads((tmp_path / "snapshot-input.txt").read_text().splitlines()[0])
    assert first["saved_source"] == {"rendered_text": "Model choices"}

    rows[0]["sku"] = "candidate answer"
    supplement.write_text("\n".join(json.dumps(row) for row in rows))
    with pytest.raises(SystemExit, match="only saved evidence"):
        method_pick.prepare_snapshots(tmp_path, supplement)


def test_shared_uncertainty_is_not_a_verified_absence():
    from _tools.method_pick import vote

    row = dict.fromkeys(grade.FIELDS, "") | {"url": "https://example.com/p/1", "specs": [],
                                            "unresolved": ["sku"]}
    key, counts = vote({"first": [row], "second": [row]})
    assert key[0]["human"] == ["sku"]
    assert counts == {"first": 5, "second": 5}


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


@pytest.mark.parametrize("serial", [False, True])
def test_method_grade_single_winner(tmp_path, monkeypatch, serial):
    from threading import Barrier

    barrier = None if serial else Barrier(6)
    started = []
    monkeypatch.setattr(grade.time, "sleep", lambda _: None)
    urls = [f"https://example.org/{i}" for i in range(12)]
    (tmp_path / "sample.txt").write_text("\n".join(urls))
    row = dict.fromkeys(grade.FIELDS, "") | {"specs": [], "sku": "A", "description": "test"}

    def collect(d):
        started.append("mcp")
        if barrier:
            barrier.wait(timeout=5)
        (d / "answer-key.jsonl").write_text(
            "\n".join(json.dumps(row | {"url": u, "human": []}) for u in urls)
        )
        return "reader"

    @contextmanager
    def session(method, recipe):
        started.append(method)
        if barrier:
            barrier.wait(timeout=5)
        data = dict(row)
        if method == "obscura":
            data["image"] = "https://example.org/different.jpg"
        if method == "embedded":
            data["sku"] = ""
        if method == "http":
            data["description"] = ""
        yield lambda url: data, [10]

    monkeypatch.setattr(grade, "session", session)
    monkeypatch.setattr(grade, "candidates", lambda recipe: iter(grade.METHODS))
    monkeypatch.setenv("CATALOG_HTTP_PROXY", "test")
    recipe = {"needed": ["sku", "description", "image"], "extractors": {"http": {}}}
    r = tmp_path / "recipe.json"
    r.write_text(json.dumps(recipe))
    model, out = grade.grade(tmp_path, recipe, collect, serial=serial)
    assert model == "reader"
    if serial:
        assert started == ["mcp", "embedded", "http", "obscura"]
    grade.publish(tmp_path, r, out)
    assert {v["method"] for v in json.loads(r.read_text())["method"].values()} == {"obscura"}


def test_hess_article_keeps_model_choices_out_of_sku():
    html = """
    <html><h1>Example</h1><p class="hess-pdp__lede">Product overview</p>
    <script type="application/ld+json">{"@type":"Product","image":"/hero.jpg"}</script>
    <a href="?model=AA800">Active model</a>
    <ul class="hess-pdp__files">
      <li><a href="/first.pdf">Variant 1 spec sheet</a></li>
      <li><a href="/second.pdf">Variant 2 spec sheet</a></li>
      <li><a href="/first.pdf">Variant 1 spec sheet</a></li>
    </ul>
    <ul class="hess-pdp__raillinks">
      <li><a href="/first.pdf">Variant 1 spec sheet</a></li>
      <li><a href="/second.pdf">Variant 2 spec sheet</a></li>
    </ul>
    <div class="hess-pdp__specpart">
      <summary>MATERIALS</summary>
      <div class="hess-pdp__specbody">
        <p>Steel</p><p class="hess-pdp__subhead">FINISH</p><p>Black</p>
      </div>
    </div>
    </html>
    """
    result = grade.extract(html, {"layout": "hess_article"})
    assert result == {
        "name": "Example",
        "sku": "",
        "image": "/hero.jpg",
        "spec_sheet": "",
        "documents": ["/first.pdf", "/second.pdf"],
        "description": "Product overview",
        "specs": [["MATERIALS", "Steel"], ["FINISH", "Black"]],
    }


def test_strip_colon_is_opt_in_for_dt_dd_rows() -> None:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_tools"))
    import method_grade

    html = '<dl class="kv"><dt>Brand:</dt><dd>Zieher</dd><dt>Ratio:</dt><dd>1:2</dd></dl>'
    rows = {"css": "dl.kv dt", "pair": ["dt", "dt + dd"]}
    assert method_grade.extract(html, {"specs": rows})["specs"] == [["Brand:", "Zieher"], ["Ratio:", "1:2"]]
    assert method_grade.extract(html, {"specs": rows | {"strip_colon": True}})["specs"] == [["Brand", "Zieher"], ["Ratio", "1:2"]]


def test_tab_cells_joiner_is_opt_in() -> None:
    html = '<a class="t" href="#p">Specs</a><div id="p"><table><tr><th>Phase</th><td>1</td></tr><tr><th>kVA</th><td>10</td></tr></table></div>'
    tab = {"css": "a.t", "tabs": True}
    assert grade.extract(html, {"specs": tab})["specs"] == [["Specs", "Phase 1 | kVA 10"]]
    assert grade.extract(html, {"specs": tab | {"cells": ": "}})["specs"] == [["Specs", "Phase: 1 | kVA: 10"]]


def test_scalar_field_can_join_visible_fragments() -> None:
    html = "<section><p>Overview.</p><ul><li>First benefit.</li><li>Second benefit.</li></ul></section>"
    nodes = {"css": "section p, section li"}
    assert grade.extract(html, {"description": nodes})["description"] == "Overview."
    assert grade.extract(html, {"description": nodes | {"join": " "}})["description"] == "Overview. First benefit. Second benefit."


def test_tab_list_rows_are_opt_in() -> None:
    html = '<a class="t" href="#p">Size</a><div id="p"><ul><li>Height: <b>4 m</b></li><li>Class II</li></ul></div>'
    tab = {"css": "a.t", "tabs": True}
    assert grade.extract(html, {"specs": tab})["specs"] == [["Size", ""]]
    assert grade.extract(html, {"specs": tab | {"list": True}})["specs"] == [["Size", "Height: 4 m\nClass II"]]


def test_loose_rows_go_to_the_title_above_them() -> None:
    html = "<div id=b><p><b>MATERIALS</b><br>Steel<br>Glass</p><p>Cork</p><p><strong><span>SIZE</span></strong><br>8 in</p><p><b>EMPTY</b></p></div>"
    rule = {"css": "#b", "lines": True, "loose": ".//b | .//strong"}
    assert grade.extract(html, {"specs": rule})["specs"] == [["MATERIALS", "Steel | Glass | Cork"], ["SIZE", "8 in"], ["EMPTY", ""]]


def test_sections_split_one_box_at_its_headings() -> None:
    html = '<div id="b"><h4>Ratings</h4><p>CM</p><b>RoHS</b><p>Yes</p><h4>Physical</h4><b>OD</b><p>1"</p><p>2"</p></div>'
    rule = {"css": "#b", "sections": "h4", "label": "b", "value": "p"}
    assert grade.extract(html, {"specs": rule})["specs"] == [["Ratings", "CM | RoHS: Yes"], ["Physical", 'OD: 1" | 2"']]


def test_columns_pairs_each_header_with_its_cell() -> None:
    import pytest

    table = '<table><tr><th>Part No.</th><th>Bore</th><th>Color</th></tr><tr><td>A1</td><td></td><td>WHITE</td></tr></table>'
    rule = {"specs": {"css": "table", "columns": True}}
    assert grade.extract(table, rule)["specs"] == [["Part No.", "A1"], ["Color", "WHITE"]]
    with pytest.raises(ValueError):  # a row with a missing cell must stop the run, never shift values
        grade.extract(table.replace("<td></td>", ""), rule)


def test_zip_pairs_two_lists_and_stops_on_unequal_length() -> None:
    html = "<div class=t><ul class=p><li>Volts:</li><li>Amps</li></ul><ul class=p><li>120</li><li>-</li></ul></div>"
    rule = {"specs": {"css": "div.t", "zip": "ul.p"}}
    assert grade.extract(html, rule)["specs"] == [["Volts", "120"], ["Amps", "-"]]
    with pytest.raises(SystemExit):  # one value missing must stop the run, never shift values
        grade.extract(html.replace("<li>120</li>", ""), rule)


def test_second_domain_is_opt_in_and_cache_only() -> None:
    plain = {"domain": "a.com"}
    two = plain | {"also_domains": ["a.store"]}
    assert grade.own_host("www.a.com", plain, True)
    assert not grade.own_host("www.a.store", plain, True)
    assert grade.own_host("www.a.store", two, True)
    assert not grade.own_host("www.a.store", two, False)
    assert not grade.own_host("evila.store", two, True)


def test_description_preserves_inline_image_text_and_dash_spacing() -> None:
    html = '<p>Series <span><img alt="Trendsitional"></span> – features</p>'
    description = {"css": "p", "inline_image_alt": "span > img[alt]"}
    text = grade.extract(html, {"description": description})["description"]
    assert text == "Series Trendsitional – features"
    assert grade.equal(text, "Series Trendsitional– features", "description", "https://a.com/")
    assert not grade.equal(text, "Series Trendsitional– options", "description", "https://a.com/")


def test_parallel_routes(tmp_path, monkeypatch):
    from threading import Barrier

    monkeypatch.chdir(tmp_path)
    Path("setup").mkdir()
    Path("setup/answers.local.yaml").touch()
    monkeypatch.setattr(grade.subprocess, "check_output", lambda *a, **kw: "3 2")
    monkeypatch.setenv("CATALOG_HTTP_PROXY_1", "http://first.test")
    monkeypatch.setenv("CATALOG_HTTP_PROXY_2", "http://second.test")
    monkeypatch.setenv("CATALOG_DOMAIN_LIMIT", "2")
    paths = grade.routes("http", 4)
    assert paths == ["", "http://first.test"]
    assert grade.routes("http_proxy", 4) == ["http://first.test", "http://second.test"]
    monkeypatch.setattr(grade.subprocess, "check_output", lambda *a, **kw: "3 0")
    assert grade.routes("obscura", 4) == ["", ""]
    with pytest.raises(SystemExit, match="disabled"):
        grade.routes("http_proxy", 4)
    barrier = Barrier(2)

    @contextmanager
    def session(method, recipe, *, proxy_url, wait):
        barrier.wait(timeout=3)
        yield lambda url: {"sku": url, "name": proxy_url or "direct"}, [0]

    monkeypatch.setattr(grade, "session", session)
    rows = {str(i): {} for i in range(4)}
    grade.capture("webkit", {}, rows, ["sku"], {"sku": {"method": "webkit"}}, paths)
    assert [r["name"] for r in rows.values()][:2] == ["direct", paths[1]]
    assert [r["sku"] for r in rows.values()] == list(rows)


def test_route_denial_stops_batch(monkeypatch):
    seen = []

    @contextmanager
    def session(method, recipe, **kwargs):
        def read(url):
            seen.append(url)
            raise RuntimeError("403")

        yield read, [0]

    monkeypatch.setattr(grade, "session", session)
    with pytest.raises(RuntimeError, match="403"):
        grade.capture("webkit", {}, {"a": {}, "b": {}, "c": {}}, [], {}, ["", "http://p.test"])
    assert "c" not in seen


def test_optional_image_disagreement_records_review_without_blocking():
    from _tools.method_pick import vote

    row = dict.fromkeys(grade.FIELDS, "") | {"url": "https://example.org/p", "specs": []}
    key, _ = vote({"a": [row], "b": [dict(row, image="/photo.jpg")]})
    assert key[0]["image_review"] and not key[0]["human"]


def test_auto_width_tracks_remaining_work(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("setup").mkdir()
    Path("setup/answers.local.yaml").touch()
    monkeypatch.delenv("DELAY", raising=False)
    monkeypatch.delenv("CATALOG_DOMAIN_LIMIT", raising=False)
    monkeypatch.setattr(grade.subprocess, "check_output", lambda *a, **kw: "-1 0")
    assert grade.routes("obscura", 147) == [""] * 147
    assert grade.request_gap() == 0


def test_benchmark_width_and_repetitions(monkeypatch):
    from _tools import model_bench

    monkeypatch.delenv("CATALOG_BENCH_BATCH", raising=False)
    monkeypatch.setattr(model_bench, "REPEATS", 3)
    ids = [f"p{i}" for i in range(19)]
    jobs = model_bench.jobs(ids, ["one", "two"])
    assert len(jobs) == 6 * len(model_bench.EFFORTS)
    assert all(job[-1] == sorted(ids) for job in jobs)
