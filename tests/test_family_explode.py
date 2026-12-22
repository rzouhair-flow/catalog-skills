import html
import json

from catalog_skills.family_explode import spec_table_parts


def table(rows, cols):
    return ('<spec-table data-column-defs="' + html.escape(json.dumps(cols), quote=True)
            + '" data-row-data="' + html.escape(json.dumps(rows), quote=True) + '"></spec-table>')


def test_spec_table_gives_each_part_with_url_and_named_specs() -> None:
    cols = [{"field": "sku", "headerName": "Catalog Number"},
            {"field": "material", "headerName": "Material"},
            {"field": "certifications", "headerName": "Certifications"}]
    rows = [{"sku": "<a href='\\/en-us\\/erico\\/products\\/efscwp1ju'><span>CWP1JU</span></a>",
             "material": "Silicon Bronze", "certifications": "CSA, UL, cUL",
             "catalog_number": "CWP1JU"},
            {"sku": "<span>CWP1JJ</span>", "material": "Silicon Bronze", "certifications": "",
             "catalog_number": "CWP1JJ"}]
    metric = [{"sku": "<span>CWP1JU</span>", "size": "12.7 mm", "catalog_number": "CWP1JU"}]
    page = table(rows, cols) + table(metric, [{"field": "sku"}, {"field": "size",
                                                                  "headerName": "Size"}])
    parts = spec_table_parts(page, "https://www.nvent.com/en-us/x")
    by = {p["catalog_number"]: p for p in parts}
    assert set(by) == {"CWP1JU", "CWP1JJ"}
    assert by["CWP1JU"]["part_url"] == "https://www.nvent.com/en-us/erico/products/efscwp1ju"
    assert by["CWP1JU"]["specs"] == {"Material": "Silicon Bronze",
                                     "Certifications": "CSA, UL, cUL", "Size": "12.7 mm"}
    assert "Certifications" not in by["CWP1JJ"]["specs"]  # empty cells are not values


def test_transposed_table_reads_parts_from_columns() -> None:
    cols = [{"field": "label", "headerName": "Catalog Number"},
            {"field": "a1", "headerName": " <a href='\\/en-us\\/eriflex\\/products\\/efseb12'>"
                                         "<span>EB12</span></a>"}]
    rows = [{"label": "Material", "a1": "Copper"}, {"label": "Width", "a1": "12 mm"}]
    page = table(rows, cols).replace("<spec-table ", '<spec-table data-grid-type="transposed" ')
    (part,) = spec_table_parts(page, "https://www.nvent.com/en-us/x")
    assert part["catalog_number"] == "EB12"
    assert part["part_url"] == "https://www.nvent.com/en-us/eriflex/products/efseb12"
    assert part["specs"] == {"Material": "Copper", "Width": "12 mm"}


def test_html_table_with_code_header_gives_parts() -> None:
    from catalog_skills.family_explode import html_table_parts
    page = ("<table><tr><th>Catalog No.</th><th>Amps</th></tr>"
            "<tr><td>QO120</td><td>20</td></tr><tr><td>QO130</td><td>30</td></tr></table>"
            "<table><tr><th>Name</th></tr><tr><td>X1</td></tr></table>")
    parts = {p["catalog_number"]: p["specs"] for p in html_table_parts(page, "https://m.test/f")}
    assert parts == {"QO120": {"Amps": "20"}, "QO130": {"Amps": "30"}}


def test_child_links_built_like_the_family_page_are_parts() -> None:
    from catalog_skills.family_explode import child_link_parts
    page = ('<a href="/en/product-1-215464-0.html">VIEW PRODUCT</a>'
            '<a href="/en/product-CAT-M5833-M2934.html">self</a>'
            '<a href="/en/about.html">About</a><a href="/de/product-9-1.html">other dir</a>')
    parts = child_link_parts(page, "https://www.te.com/en/product-CAT-M5833-M2934.html")
    assert [(p["catalog_number"], p["part_url"]) for p in parts] == [
        ("1-215464-0", "https://www.te.com/en/product-1-215464-0.html")]


def test_fallback_browser_is_headless_when_headed_is_opted_out(monkeypatch) -> None:
    from catalog_skills.playwright_fetch import PlaywrightHtmlFetcher, fallback_browser
    monkeypatch.setenv("CATALOG_HEADED_FALLBACK", "0")
    assert isinstance(fallback_browser(), PlaywrightHtmlFetcher)



def test_visible_fallback_browser_uses_the_user_proxy(monkeypatch, tmp_path) -> None:
    import catalog_skills.playwright_fetch as pf
    monkeypatch.setattr(pf, "detect_runtime", lambda: type("R", (), {"mode": "harness"})())
    monkeypatch.setattr(pf.shutil, "which", lambda _: "/usr/bin/npx")
    monkeypatch.setenv("CATALOG_HTTP_PROXY", "192.0.2.4:8080:u:p")
    assert pf.fallback_browser(tmp_path).proxy is None  # rung 2: no proxy unless asked
    b = pf.fallback_browser(tmp_path, use_proxy=True)
    assert b.headed and b.proxy == "http://u:p@192.0.2.4:8080"



def test_second_browser_gets_its_own_profile_when_locked(tmp_path, monkeypatch) -> None:
    import os

    from catalog_skills import playwright_fetch as pf

    monkeypatch.setattr(pf, "detect_runtime", lambda: type("R", (), {"mode": "harness"})())
    monkeypatch.setattr(pf.shutil, "which", lambda _: "/usr/bin/npx")
    monkeypatch.delenv("CATALOG_BROWSER_PROFILE", raising=False)
    first = pf.fallback_browser(tmp_path)
    (tmp_path / "browser-profile").mkdir()
    os.symlink("host-123", tmp_path / "browser-profile" / "SingletonLock")
    second = pf.fallback_browser(tmp_path)
    assert str(first.user_data_dir).endswith("browser-profile")
    assert str(second.user_data_dir).endswith(f"browser-profile-{os.getpid()}")
