"""Offline tests for catalog-audit, catalog-gather, catalog-recon, and eval script."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

from catalog_skills.catalog_cli import _require_prefix
from catalog_skills.catalog_ops import (
    extract_compact_page_evidence,
    extract_pdf_catalog_data,
    extract_pdf_specs,
    fetch_and_extract_pages,
    plan_free_gather,
    probe_free_platform,
    summarize_criteria_delta,
)
from catalog_skills.domain_memory import (
    DomainMemory,
    clear_proxy_config,
    detect_js_shell,
    resolve_proxy,
    save_proxy_config,
)
from catalog_skills.etim_shortlist import (
    build_candidate_request_item,
    build_hint_pass2_unit,
    group_products_into_clusters,
    merge_pass2_decisions,
)
from catalog_skills.etim_taxonomy import EtimTaxonomyIndex
from catalog_skills.playwright_fetch import normalize_proxy_url, redact_proxy_url
from catalog_skills.validators import (
    check_pilot_sample,
    validate_catalog_audit,
    validate_etim_sheet,
    validate_recon_config,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_worker_prefix_isolation() -> None:
    _require_prefix("audit-skills-1", "audit-")
    _require_prefix("recon-skills-1", "recon-")
    with pytest.raises(ValueError, match="audit-"):
        _require_prefix("recon-skills-1", "audit-")
    with pytest.raises(ValueError, match="recon-"):
        _require_prefix("audit-skills-1", "recon-")


def test_compact_page_evidence_strips_noise_and_keeps_product_facts() -> None:
    html = """
    <html>
      <head>
        <title>TBR20-W Duplex Receptacle</title>
        <meta property="og:image" content="/img/tbr20.jpg" />
        <script type="application/ld+json">
          {"@type": "Product", "sku": "TBR20-W", "name": "20A Duplex Receptacle"}
        </script>
        <script>console.log("ignore me");</script>
      </head>
      <body>
        <nav>Mega Menu Navigation Noise</nav>
        <h1>TBR20-W 20A Duplex Receptacle</h1>
        <a href="/docs/tbr20-spec.pdf">Download Spec Sheet</a>
        <img src="/img/logo.png" />
        <img src="/img/tbr20-main.jpg" />
        <table><tr><th>Voltage</th><td>125 V</td></tr></table>
        <footer>Copyright Footer Noise</footer>
      </body>
    </html>
    """
    ev = extract_compact_page_evidence("https://maker.example/p/tbr20-w", html)
    assert ev["json_ld_products"][0]["sku"] == "TBR20-W"
    assert ev["sku"] == "TBR20-W"
    assert ev["spec_sheet_url"] == "https://maker.example/docs/tbr20-spec.pdf"
    assert ev["spec_links"][0]["url"] == "https://maker.example/docs/tbr20-spec.pdf"
    assert ev["image_urls"] == ["https://maker.example/img/tbr20-main.jpg"]
    assert ev["specifications"]["Voltage"] == "125 V"
    assert ["Voltage", "125 V"] in ev["table_rows"]
    assert "Mega Menu" not in ev["text_excerpt"]
    assert "ignore me" not in ev["text_excerpt"]


def test_compact_evidence_extracts_non_table_specs_and_strips_click_here() -> None:
    html = """
    <html>
      <body>
        <h1>Weatherproof Cover</h1>
        <span class="leviton-pd-skuid">Part #: WP1S-GY</span>
        <dl><dt>Color</dt><dd>Gray</dd><dt>RoHS</dt><dd>Compliant Click Here</dd></dl>
        <div class="spec-row">
          <div class="spec-label">Mounting</div>
          <div class="spec-value">Vertical</div>
        </div>
        <ul><li><strong>Pack Size:</strong> 10</li></ul>
        <a href="/docs/wp1s-install.pdf">Installation Guide</a>
        <a href="/docs/wp1s-datasheet.pdf">Product Spec Sheet</a>
      </body>
    </html>
    """
    ev = extract_compact_page_evidence("https://leviton.com/products/wp1s-gy", html)
    assert ev["sku"] == "WP1S-GY"
    assert ev["specifications"]["Color"] == "Gray"
    assert ev["specifications"]["RoHS"] == "Compliant"
    assert ev["specifications"]["Mounting"] == "Vertical"
    assert ev["pack_size"] == "10"
    assert ev["spec_sheet_url"] == "https://leviton.com/docs/wp1s-datasheet.pdf"


def test_sheet_validator_accepts_hyphenated_voltage_ratings() -> None:
    unit = {
        "unit": {"id": 99, "kind": "sheet"},
        "features": "EF001438 (N) Nominal voltage [ETIM unit: V]",
        "sheet": {"text": "Operating Voltage: 120-230-277VAC 60Hz."},
        "parts": [{"id": 1, "part_number": "W5621", "rider": False}],
    }
    proposal = {
        "sheet_check": {"verdict": "matches", "evidence": "Operating Voltage: 120-230-277VAC"},
        "common": [
            {"feature_id": "EF001438", "number": 277, "unit": "V", "quote": "120-230-277VAC"}
        ],
        "parts": [],
    }
    assert validate_etim_sheet(unit, proposal).ok


def test_etim_shortlist_builder_attaches_pdf_excerpt_and_clusters() -> None:
    products = [
        {
            "slug": "leviton",
            "requested_url": "https://leviton.com/p/a",
            "sku": "A1",
            "product_name": "Cover A1",
            "category": "Covers",
            "description": "Weatherproof cover",
            "pdf_excerpt": "Surface mount outdoor weatherproof box cover.",
            "specifications": {"Type": "Weatherproof Cover"},
            "candidates": ["EC002655 Cover for box/housing"],
        },
        {
            "slug": "leviton",
            "requested_url": "https://leviton.com/p/b",
            "sku": "A2",
            "product_name": "Cover A2",
            "category": "Covers",
            "description": "Weatherproof cover 2-gang",
            "pdf_excerpt": "Surface mount outdoor weatherproof box cover.",
            "specifications": {"Type": "Weatherproof Cover"},
            "candidates": ["EC002655 Cover for box/housing"],
        },
    ]
    req = build_candidate_request_item(products[0], industry="electrical")
    assert "Surface mount outdoor" in req["description"]
    assert "Type: Weatherproof Cover" in req["identity_facts"]
    clusters = group_products_into_clusters(products, cluster_by_category=True)
    assert len(clusters) == 1
    assert clusters[0]["product_count"] == 2
    assert len(clusters[0]["product_urls"]) == 2


def test_catalog_audit_validator() -> None:
    job = {
        "item": {
            "id": 77,
            "kind": "audit",
            "payload": {"sample": [{"ref": "p1", "url": "https://maker.example/p/tbr20-w"}]},
        }
    }
    valid = {
        "summary": "Verified TBR20-W live product page.",
        "observations": [
            {
                "ref": "p1",
                "fetched": True,
                "page_kind": "product",
                "part_numbers": ["TBR20-W"],
                "has_image": True,
            }
        ],
    }
    assert validate_catalog_audit(job, valid).ok

    bad_ref = {**valid, "observations": [{**valid["observations"][0], "ref": "unknown-ref"}]}
    res = validate_catalog_audit(job, bad_ref)
    assert not res.ok
    assert any("not in served payload.sample" in e for e in res.errors)


def test_plan_free_gather_enforces_concurrency_cap_and_skips_paid() -> None:
    pipeline = {
        "rows": [
            {"slug": "paid-brand", "blocking_stage": "image_recapture", "rep_firms": 10},
            {"slug": "free-brand-1", "blocking_stage": "pdf_backfill", "rep_firms": 8},
            {"slug": "free-brand-2", "blocking_stage": "spec_capture", "rep_firms": 5},
        ]
    }
    under_cap_runs = {"runs": [{"status": "running"} for _ in range(7)]}
    plan = plan_free_gather(pipeline, under_cap_runs, max_runs=4, max_live_runs=8)
    assert plan["headroom"] == 1
    assert not plan["blocked_by_cap"]
    assert [s["slug"] for s in plan["selected"]] == ["free-brand-1"]
    assert [s["slug"] for s in plan["skipped_paid"]] == ["paid-brand"]

    at_cap_runs = {"runs": [{"status": "running"} for _ in range(8)]}
    capped = plan_free_gather(pipeline, at_cap_runs, max_runs=4, max_live_runs=8)
    assert capped["blocked_by_cap"] is True
    assert capped["selected"] == []
    free = [{"slug": str(n), "blocking_stage": "spec_capture"} for n in range(15)]
    assert len(plan_free_gather({"rows": free}, at_cap_runs)["selected"]) == len(free)

    busy = [{"status": "running", "slug": "0"}]
    plan = plan_free_gather({"rows": [*free, *free]}, busy)
    assert len(plan["selected"]) == len(free) - 1

    delta = summarize_criteria_delta(
        {"criteria": [{"stage": "documents", "pct": 10.0, "verdict": "gap"}]},
        {"criteria": [{"stage": "documents", "pct": 95.0, "verdict": "ok"}]},
    )
    assert delta["changed"]["documents"]["after"]["verdict"] == "ok"


def test_recon_config_blocks_firecrawl_and_pilot_catches_collisions() -> None:
    assert validate_recon_config("strategy: direct\nsitemap_url: https://m.example/sitemap.xml").ok
    for forbidden in (
        "strategy: static\n",
        "strategy: spa\n",
        "discovery:\n  mode: firecrawl_map\n",
        "code: ctx.render(url)\n",
    ):
        assert not validate_recon_config(forbidden).ok

    good_sample = [
        {
            "sku": f"SKU-{i}",
            "name": f"Device {i}",
            "image_url": f"https://m.example/i/{i}.jpg",
            "spec_sheet_url": f"https://m.example/s/{i}.pdf",
            "product_url": f"https://m.example/p/{i}",
        }
        for i in range(5)
    ]
    assert check_pilot_sample(good_sample).ok

    nvent_empty = [
        {"sku": f"SKU-{i}", "name": f"Device {i}", "product_url": f"https://m.example/p/{i}"}
        for i in range(5)
    ]
    res_empty = check_pilot_sample(nvent_empty)
    assert not res_empty.ok
    assert any("nVent shape" in e for e in res_empty.errors)

    img_collision = [
        {
            "sku": f"SKU-{i}",
            "name": f"Device {i}",
            "image_url": "https://m.example/logo.png",
            "spec_sheet_url": f"https://m.example/s/{i}.pdf",
        }
        for i in range(5)
    ]
    res_img = check_pilot_sample(img_collision)
    assert not res_img.ok
    assert any("Image collision" in e for e in res_img.errors)


@pytest.mark.asyncio
async def test_probe_free_platform_detects_shopify_and_robots() -> None:
    def shopify_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        if request.url.path == "/products.json":
            return httpx.Response(200, json={"products": [{"id": 1}, {"id": 2}]})
        return httpx.Response(404)

    async with httpx.AsyncClient(transport=httpx.MockTransport(shopify_handler)) as http:
        res = await probe_free_platform("shop.example", client=http)
        assert res["recommended_strategy"] == "shopify-json"
        assert res["sample_count"] == 2

    def robots_blocked_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /\n")
        return httpx.Response(200, text="ok")

    async with httpx.AsyncClient(transport=httpx.MockTransport(robots_blocked_handler)) as http:
        res = await probe_free_platform("blocked.example", client=http)
        assert res["recommended_strategy"] == "direct"

    def transport_fail_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("network down", request=request)

    async with httpx.AsyncClient(transport=httpx.MockTransport(transport_fail_handler)) as http:
        res = await probe_free_platform("offline.example", client=http)
        assert res["recommended_strategy"] == "error"
        assert res["blocker_reason"] == "transport_error"
        assert res["errors"]


def test_replay_sample_100_prepare_hides_references_and_scores_cleanly(tmp_path: Path) -> None:
    mini_sample = {
        "benchmark": "test",
        "manufacturers": [
            {
                "slug": "maker",
                "name": "Maker",
                "discovery_seed_url": "https://maker.example/",
                "products": [
                    {
                        "rank": 1,
                        "product_url": "https://maker.example/p/x1",
                        "source_product_id": 101,
                        "reference": {
                            "sku": "X1-100",
                            "etim_class_id": "EC000125",
                            "product_name": "Widget X1",
                            "image_url": "https://maker.example/i/x1.jpg",
                            "spec_sheet_url": "https://maker.example/s/x1.pdf",
                            "specifications": {"Voltage": "120 V", "_features": "ignore"},
                        },
                    }
                ],
            }
        ],
    }
    sample_path = tmp_path / "sample.json"
    sample_path.write_text(json.dumps(mini_sample), encoding="utf-8")
    run_dir = tmp_path / "run"

    p1 = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "replay_sample_100.py"),
            "prepare",
            "--sample-file",
            str(sample_path),
            "--run-dir",
            str(run_dir),
        ],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert p1.returncode == 0, p1.stderr
    blind = json.loads((run_dir / "blind-inputs.json").read_text(encoding="utf-8"))
    assert "reference" not in blind["manufacturers"][0]["products"][0]

    extracted = {
        "products": [
            {
                "slug": "maker",
                "requested_url": "https://maker.example/p/x1",
                "fetched": True,
                "sku": "X1-100",
                "product_name": "Widget X1",
                "image_url": "https://maker.example/i/x1.jpg",
                "spec_sheet_url": "https://maker.example/s/x1.pdf",
                "specifications": {"Voltage": "120V"},
                "etim_class_id": "EC000125",
            }
        ]
    }
    ext_path = run_dir / "extracted.json"
    ext_path.write_text(json.dumps(extracted), encoding="utf-8")
    p2 = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "replay_sample_100.py"),
            "score",
            "--sample-file",
            str(sample_path),
            "--extracted-file",
            str(ext_path),
            "--run-dir",
            str(run_dir),
        ],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert p2.returncode == 0, p2.stderr
    score = json.loads((run_dir / "score.json").read_text(encoding="utf-8"))["totals"]
    assert score["sku_exact"] == 1
    assert score["spec_match"] == 1
    assert score["etim_match"] == 1


def test_proxy_normalization_and_redaction() -> None:
    norm = normalize_proxy_url("203.0.113.10:8080:demo_user:demo_pass")
    assert norm == "http://demo_user:demo_pass@203.0.113.10:8080"
    assert redact_proxy_url(norm) == "http://***:***@203.0.113.10:8080"
    assert normalize_proxy_url("http://proxy.example:3128") == "http://proxy.example:3128"
    assert normalize_proxy_url("") is None
    with pytest.raises(ValueError, match="Proxy"):
        normalize_proxy_url("bad:port:only")


def test_etim_taxonomy_index_ranks_electrical_classes_accurately() -> None:
    taxonomy = [
        {
            "class_id": "EC000125",
            "description": "Socket outlet",
            "synonyms": ["Duplex receptacle", "Wall receptacle"],
            "group": "Domestic switching devices",
        },
        {
            "class_id": "EC002655",
            "description": "Cover for box/housing for surface mounting on the wall/ceiling",
            "synonyms": ["Weatherproof box cover"],
            "group": "Installation boxes",
        },
        {
            "class_id": "EC001744",
            "description": "Downlight/spot/floodlight",
            "synonyms": ["LED floodlight", "Track luminaire"],
            "group": "Luminaires",
        },
        {
            "class_id": "EC011097",
            "description": "Welding electrode",
            "synonyms": ["Stick electrode"],
            "group": "Welding",
        },
    ]
    index = EtimTaxonomyIndex(taxonomy)
    c1 = index.rank({"product_name": "20A 125V Tamper-Resistant Duplex Receptacle"})
    assert c1[0].startswith("EC000125")

    c2 = index.rank({"product_name": "1-Gang Weatherproof Flip-Lid Box Cover"})
    assert c2[0].startswith("EC002655")

    c3 = index.rank({"product_name": "E6011 14 in Welding Rod - 1lb"})
    assert c3[0].startswith("EC011097")


def test_eval_skills_batch_offline_mock_runs_cleanly(tmp_path: Path) -> None:
    json_out = tmp_path / "eval.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "eval_skills_batch.py"),
            "--offline-mock",
            "--json-out",
            str(json_out),
        ],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "| `offline-mock` |" in proc.stdout
    data = json.loads(json_out.read_text(encoding="utf-8"))
    assert data[0]["validator_pass_rate"] == 1.0
    assert data[0]["agreement_rate"] == 1.0


def test_widget_h1_filtered_and_inline_faspecs_extracted_without_truncation() -> None:
    long_note = "Lightcloud Blue wireless control system. " + ("detail " * 60)
    html = f"""
    <html>
      <head>
        <title>T34FAHE-2X4/LCBS/E - RAB Lighting</title>
        <script>
          var faspecs = [{{
            "name": "T34FAHE-2X4/LCBS/E",
            "description": "HIGH EFFICACY BL PANEL 2X4 30W LED",
            "weight": "9.6 lbs",
            "finish": "White",
            "specs": {{
              "Lightcloud": {{
                "Lightcloud Blue": {{
                  "name": "Lightcloud Blue",
                  "description": {json.dumps(long_note)}
                }}
              }},
              "Other": {{
                "5-Year Limited Warranty": {{
                  "name": "5-Year Limited Warranty",
                  "description": "Covers light output, driver performance and paint finish."
                }}
              }}
            }}
          }}];
        </script>
      </head>
      <body>
        <h1>Live Chat</h1>
        <h1>Contact us</h1>
        <h1>Where to Buy</h1>
      </body>
    </html>
    """
    rab_url = "https://www.rablighting.com/product/T34FAHE-2X4/LCBS/E"
    ev = extract_compact_page_evidence(rab_url, html)
    assert ev["h1"] == ""
    assert ev["product_name"] == "T34FAHE-2X4/LCBS/E - RAB Lighting"
    assert ev["specifications"]["Catalog Description"] == "HIGH EFFICACY BL PANEL 2X4 30W LED"
    assert ev["specifications"]["Weight (lbs)"] == "9.6"
    assert ev["specifications"]["Warranty"] == "5-Year Limited Warranty"
    assert "driver performance" in ev["specifications"]["Warranty Details"]
    assert len(ev["specifications"]["Lightcloud Blue"]) > 350


def test_microdata_and_jsonld_brand_offers_extracted() -> None:
    html = """
    <html>
      <body>
        <ul itemscope itemtype="http://schema.org/BreadcrumbList">
          <li itemprop="itemListElement"><span itemprop="name">Home</span></li>
          <li itemprop="itemListElement"><span itemprop="name">Swine Handling Equipment</span></li>
          <li itemprop="itemListElement"><span itemprop="name">Electric Livestock Prods</span></li>
        </ul>
        <div itemscope itemtype="http://schema.org/Product">
          <h1 itemprop="name">Hornet 2600 Prod Handle</h1>
          <meta itemprop="sku" content="HAG-HHCS2600" />
          <div itemprop="offers" itemscope itemtype="http://schema.org/Offer">
            <meta itemprop="price" content="107.11" />
            <meta itemprop="availability" content="http://schema.org/InStock" />
          </div>
        </div>
      </body>
    </html>
    """
    ev = extract_compact_page_evidence("https://www.hogslat.com/hornet-2600", html)
    assert ev["sku"] == "HAG-HHCS2600"
    assert ev["json_ld_products"][0]["availability"] == "InStock"
    assert ev["json_ld_products"][0]["list_price_usd"] == "107.11"
    assert "availability" not in ev["specifications"]
    assert "list_price_usd" not in ev["specifications"]
    assert (
        ev["specifications"]["breadcrumb"]
        == "Swine Handling Equipment / Electric Livestock Prods"
    )

    jsonld_html = """
    <html><head>
      <script type="application/ld+json">
        {"@type": "Product", "name": "Motor Clips", "sku": "M08096",
         "brand": {"@type": "Brand", "name": "MARS"}}
      </script>
    </head><body><h1>Motor Clips</h1></body></html>
    """
    ev2 = extract_compact_page_evidence("https://rectorseal.com/m08096/", jsonld_html)
    assert ev2["specifications"]["Brand"] == "MARS"


def test_extract_pdf_specs_parses_technical_data_and_variants_table() -> None:
    pdf_text = """
Technical Data
Switching Function        See table of Microswitch        Operating Temperature        -30 to 85 C
Actuating Force           4.5 N                           Protection Class             IP66

Variants

Diameter   Switching cur-   Electrical      Order Number
           rent             contact

22mm       5A               SPDT            3-155-360
"""
    specs = extract_pdf_specs(
        pdf_text,
        url="https://www.schurter.com/en/datasheet/MSM_II_MO_SPDT",
    )
    assert specs["Series"] == "MSM_II_MO_SPDT"
    assert specs["Diameter"] == "22mm"
    assert specs["Switching current"] == "5A"
    assert specs["Electrical contact"] == "SPDT"
    assert specs["Actuating Force"] == "4.5 N"
    assert specs["Protection Class"] == "IP66"


@pytest.mark.asyncio
async def test_domain_memory_proxy_config_and_discovered_api(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CATALOG_HTTP_PROXY", raising=False)
    monkeypatch.delenv("HTTPS_PROXY", raising=False)
    cfg = tmp_path / "proxy.json"
    saved = save_proxy_config("203.0.113.10:8080:demo_u:demo_p", cfg)
    assert saved["redacted"] == "http://***:***@203.0.113.10:8080"
    resolved, src = resolve_proxy(config_path=cfg)
    assert resolved == "http://demo_u:demo_p@203.0.113.10:8080"
    assert src == "config"
    assert clear_proxy_config(cfg) is True

    spa_html = """
    <html><head><title>OmniScape Post Top</title></head><body>
      <h1>Lumec OmniScape</h1>
      <script>
        window.__INITIAL_STATE__ = {
          productSearchUrl: "https://api.microservices.signify.com/api/product/v1/gen/en_US/search"
        };
      </script>
    </body></html>
    """
    product_url = (
        "https://www.genlyte.com/en-us/products/outdoor-luminaires/decorative-outdoor/"
        "posttop/lumec/omniscape-led-post-top/LP_CF_10997674_EU/family?item=SC-11009266"
    )
    ev0 = extract_compact_page_evidence(product_url, spa_html)
    is_shell, reasons, api_info = detect_js_shell(product_url, spa_html, ev0)
    assert is_shell is True
    assert api_info and api_info["kind"] == "signify_product_search"
    assert any("embedded_api" in r for r in reasons)

    def _handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "api.microservices.signify.com":
            return httpx.Response(
                200,
                json={
                    "results": [
                        {
                            "sku": {"value": "SC-11009266"},
                            "displayed_order_code": {"value": "S-OSPxHx-C-135W-827-G1-2"},
                            "name": {"value": "OmniScape Post Top 135W"},
                            "brand": {"value": "Lumec"},
                            "type": {"value": "SemiConfigured"},
                            "ies": {"value": "https://www.docs.signify.com/assets/IES/test.ies"},
                            "filter_values": {
                                "value": [
                                    "FG_LP_LUMFLUX_RANGE: 12,282",
                                    "FG_LP_EFFICACY_RANGE: 91.6",
                                ]
                            },
                        }
                    ]
                },
            )
        return httpx.Response(200, text=spa_html)

    mem_path = tmp_path / "domain-profiles.json"
    mem = DomainMemory(mem_path)
    async with httpx.AsyncClient(transport=httpx.MockTransport(_handler)) as client:
        rows = await fetch_and_extract_pages(
            [product_url], domain_memory=mem, client=client
        )
    assert len(rows) == 1
    assert rows[0]["sku"] == "S-OSPxHx-C-135W-827-G1-2"
    assert rows[0]["transport"] == "discovered_api"
    assert rows[0]["specifications"]["lumflux"] == "12,282"
    assert rows[0]["specifications"]["efficacy"] == "91.6"

    reloaded = DomainMemory(mem_path)
    prof = reloaded.get("www.genlyte.com")
    assert prof is not None
    assert prof["transport"] == "discovered_api"
    assert prof["needs_js_render"] is False
    assert "demo_p" not in mem_path.read_text(encoding="utf-8")


async def test_blocked_profile_rediscovered_when_run_gains_proxy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CATALOG_HTTP_PROXY", raising=False)
    url = "https://shop.example.com/product/abc-1"
    mem = DomainMemory(tmp_path / "domain-profiles.json")
    mem.upsert(
        "shop.example.com",
        {
            "transport": "blocked",
            "blocked_reason": "cloudflare_challenge",
            "signals": {"direct_status": 403, "proxy_status": None},
        },
    )
    html = "<html><body><h1>Widget ABC-1</h1><p>SKU: ABC-1</p></body></html>"
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _r: httpx.Response(200, text=html))
    ) as client:
        cached_only = await fetch_and_extract_pages([url], domain_memory=mem, client=client)
        assert cached_only[0]["transport"] == "blocked_cached"

        rows = await fetch_and_extract_pages(
            [url], domain_memory=mem, client=client, proxy="203.0.113.10:8080:u:p"
        )
    assert rows[0]["fetched"] is True
    assert not (mem.get("shop.example.com") or {}).get("blocked_reason")


def test_etim_hint_pass2_re_shortlist_and_merge() -> None:
    taxonomy = [
        {
            "class_id": "EC004966",
            "description": "Profile for light ribbon/-hose/-strip",
            "synonyms": ["Aluminum LED channel", "LED strip profile"],
            "group": "Luminaires",
        },
        {
            "class_id": "EC000125",
            "description": "Socket outlet",
            "synonyms": ["Duplex receptacle"],
            "group": "Domestic switching devices",
        },
    ]
    index = EtimTaxonomyIndex(taxonomy)
    pass1_unit = {
        "unit": {"id": 1, "kind": "classify", "shortlist_source": "local_taxonomy"},
        "instructions": "test",
        "clusters": [
            {
                "cluster_id": 1,
                "manufacturer": "wac-lighting",
                "samples": [{"name": "CH-DEEP-AL", "description": "", "specs_preview": {}}],
                "candidates": ["EC000125 Socket outlet [Domestic switching devices]"],
            }
        ],
    }
    pass1_prop = {
        "decisions": [
            {
                "cluster_id": 1,
                "class_id": None,
                "confidence": 0.2,
                "rationale": "Missing profile class.",
                "what_it_is": "Aluminum LED channel profile for light ribbon strip",
            }
        ]
    }
    p2_unit = build_hint_pass2_unit(pass1_unit, pass1_prop, index)
    assert len(p2_unit["clusters"]) == 1
    assert any(c.startswith("EC004966") for c in p2_unit["clusters"][0]["candidates"])

    merged = merge_pass2_decisions(
        pass1_prop,
        {
            "decisions": [
                {
                    "cluster_id": 1,
                    "class_id": "EC004966",
                    "confidence": 0.92,
                    "rationale": "Matches LED strip channel profile.",
                }
            ]
        },
    )
    assert merged["decisions"][0]["class_id"] == "EC004966"


def test_html_ordering_matrix_and_og_image_precedence() -> None:
    html = """
    <html>
      <head>
        <title>Logos 23W W Track Luminaire (WHK-LED23E-27-BK) | WAC Lighting</title>
        <meta property="og:image" content="https://waclighting.com/img/hero.jpg" />
      </head>
      <body>
        <img src="https://waclighting.com/img/thumb-first.jpg" />
        <a href="/storage/specsheet_pdf/LED23-W_SPSHT.pdf">Spec Sheet</a>
        <table>
          <tr><th>system type &amp; voltage</th><th>model</th><th>finish</th></tr>
          <tr><td>WHK - 277 VAC</td><td>LED23</td><td>BK - Black</td></tr>
          <tr><td>WHK - 277 VAC</td><td>LED23</td><td>WT - White</td></tr>
        </table>
      </body>
    </html>
    """
    ev = extract_compact_page_evidence("https://waclighting.com/product/logos-3/", html)
    assert ev["grain"] == "family"
    assert ev["sku"] == "LED23-W"
    assert ev["specifications"]["model"] == "LED23-W"
    assert ev["specifications"]["order_number"] == "WHK-LED23E-27-BK"
    assert "LED23-W" in ev["variant_skus"]
    assert "WHK-LED23E-27-BK" in ev["variant_skus"]
    assert ev["image_url"] == "https://waclighting.com/img/hero.jpg"


def test_pdf_catalog_data_explodes_multipage_wrapped_and_afl_tables() -> None:
    schurter_pdf = """
Variants

Diameter   Switching cur-   Electrical      Order Number
           rent             contact

16mm       100mA            SPDT            3-145-122
\x0c
MSM II MO SPDT   https://www.schurter.com
22mm       5A               SPDT            l  3-150-116

Availability for all products can be searched real-time
"""
    s_data = extract_pdf_catalog_data(
        schurter_pdf,
        url="https://www.schurter.com/en/datasheet/MSM_II_MO_SPDT",
    )
    assert "3-145-122" in s_data["variant_skus"]
    assert "3-150-116" in s_data["variant_skus"]
    v2 = next(v for v in s_data["variants"] if v["sku"] == "3-150-116")
    assert v2["specs"]["Diameter"] == "22mm"
    assert v2["specs"]["Switching current"] == "5A"

    afl_wrapped = """
Ordering Information
CATALOG           GROUNDING     PIPE SPS
NUMBER            MIN           SIZE
GH13              4 Stranded    6
GW100-25          2/0 Stranded  6

Ordering Information
Description                                          AFL NO.
Includes: Fujikura 35S Fusion Splicer                S018513
  extra kit details continued on next line
Tool Kit Option                                      FH-60-LT900
"""
    a_data = extract_pdf_catalog_data(afl_wrapped)
    assert {"GH13", "GW100-25", "S018513", "FH-60-LT900"}.issubset(set(a_data["variant_skus"]))


def test_universal_grid_colon_specs_boilerplate_pdf_and_nuxt_docs() -> None:
    nuxt_payload = [
        {"product-999-en": 1},
        {"catalogNumber": 2, "dataSheets": 3},
        "PLUG6-SQ",
        [4],
        {"type": 5, "url": 6, "altText": 7, "locale": 8, "accessRequired": 9},
        "SPECIFICATIONS",
        "https://cdn.example/specs/PLUG6-SQ.pdf",
        "PLUG6-SQ Spec Sheet",
        "en-US",
        False,
    ]
    html = f"""
    <html>
      <head>
        <title>PLUG6-SQ Insert Plug</title>
        <script id="__NUXT_DATA__" type="application/json">{json.dumps(nuxt_payload)}</script>
      </head>
      <body>
        <header><a href="/Prop65.pdf">Prop 65 Notice</a></header>
        <h1>PLUG6-SQ 2-in Plug</h1>
        <div class="border-gray-200 grid grid-cols-2">
          <div>Material</div><div>Iron</div>
        </div>
        <div class="product-tech-specs-item">
          <ul><li>Voltage: 120 V</li><li>Color: White</li></ul>
        </div>
        <footer>
          <a href="/Forced_Labour_Report_FY_2025.pdf">Forced Labour Report</a>
        </footer>
      </body>
    </html>
    """
    ev = extract_compact_page_evidence("https://vendor.example/p/999", html)
    assert ev["sku"] == "PLUG6-SQ"
    assert ev["specifications"]["Material"] == "Iron"
    assert ev["specifications"]["Voltage"] == "120 V"
    assert ev["specifications"]["Color"] == "White"
    assert ev["spec_sheet_url"] == "https://cdn.example/specs/PLUG6-SQ.pdf"


def test_angular_template_bindings_rejected_and_flagged_as_js_shell() -> None:
    html = """
    <html>
      <head><meta itemprop="sku" ng-attr-content="{{productDetails.itemCode}}" /></head>
      <body>
        <h1>{{getShortDescTitleValue()}}</h1>
        <table>
          <tr><td>{{leftSpecification.attributeName}}</td><td>{{leftSpecification.attributeValue}}</td></tr>
          <tr><td>{{leftPackaging.attributeName}}</td><td>{{leftPackaging.attributeValue}}</td></tr>
        </table>
      </body>
    </html>
    """
    url = "https://vendor.example/en/products/p204745.html#pn=SA350-15"
    ev = extract_compact_page_evidence(url, html)
    assert not any("{{" in k or "{{" in v for k, v in ev["specifications"].items())
    is_shell, reasons, _ = detect_js_shell(url, html, ev)
    assert is_shell is True
    assert any(r.startswith("unrendered_template_bindings") for r in reasons)
    assert any(r == "fragment_pn_missing_from_ssr_text" for r in reasons)



def test_pass2_overrides_low_confidence_pick_only_when_more_confident() -> None:
    from catalog_skills.etim_shortlist import merge_pass2_decisions

    pass1 = {
        "decisions": [
            {"cluster_id": 1, "class_id": "EC000001", "confidence": 0.5, "rationale": "weak"},
            {"cluster_id": 2, "class_id": "EC000002", "confidence": 0.7, "rationale": "ok"},
            {"cluster_id": 3, "class_id": None, "confidence": 0.2, "rationale": "none"},
        ]
    }
    pass2 = {
        "decisions": [
            {"cluster_id": 1, "class_id": "EC000009", "confidence": 0.9, "rationale": "p2"},
            {"cluster_id": 2, "class_id": "EC000008", "confidence": 0.6, "rationale": "p2"},
            {"cluster_id": 3, "class_id": "EC000007", "confidence": 0.4, "rationale": "p2"},
        ]
    }
    got = {d["cluster_id"]: d["class_id"] for d in merge_pass2_decisions(pass1, pass2)["decisions"]}
    assert got == {1: "EC000009", 2: "EC000002", 3: "EC000007"}


def test_larson_style_page_self_labelled_cells_scoped_microdata_and_part_label() -> None:
    html = """
    <html><body>
    <div itemscope itemtype="https://schema.org/Product">
      <span itemprop="manufacturer" itemscope itemtype="https://schema.org/Organization">
        <meta itemprop="name" content="Larson Electronics LLC"></span>
      <h1 itemprop="name">161 kV Coupling Capacitor Voltage Transformer</h1>
    </div>
    <input id="SKUUrl" value="">
    <div id="ProductHeaderSkuDescription">Part #: MT-HV-CCVT-R7-A11</div>
    <table>
      <tr><td><strong>Unit Type:</strong>&nbsp;Liquid Filled</td><td>Meets IEEE C57.13</td></tr>
      <tr><td><strong>Phase:</strong>&nbsp;Single Phase</td><td>&nbsp;</td></tr>
      <tr><td>Voltage</td><td>161 kV</td></tr>
    </table>
    </body></html>
    """
    ev = extract_compact_page_evidence("https://www.larsonelectronics.com/product/340102/x", html)
    assert ev["product_name"] == "161 kV Coupling Capacitor Voltage Transformer"
    assert ev["sku"] == "MT-HV-CCVT-R7-A11"
    specs = ev["specifications"]
    assert specs["Unit Type"] == "Liquid Filled"
    assert specs["Phase"] == "Single Phase"
    assert specs["Voltage"] == "161 kV"
    assert "Meets IEEE C57.13" not in specs.values()


async def test_blocked_page_under_cached_profile_escalates_to_browser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import catalog_skills.catalog_ops as ops
    from catalog_skills.runtime_env import detect_runtime

    page = (
        "<html><body><h1>Relay R-100</h1><p>SKU: R-100</p><table>"
        + "".join(f"<tr><td>Spec {i}</td><td>Value {i}</td></tr>" for i in range(10))
        + "</table></body></html>"
    )

    class FakeBrowser:
        def __init__(self, **_kw: object) -> None: ...
        async def __aenter__(self) -> FakeBrowser:
            return self
        async def __aexit__(self, *_a: object) -> None: ...
        async def fetch_html(self, url: str, *, wait_seconds: float = 0) -> tuple[str, str]:
            return url, page

    monkeypatch.setattr(ops, "PlaywrightHtmlFetcher", FakeBrowser)
    mem = DomainMemory(tmp_path / "domain-profiles.json")
    mem.upsert("shop.example.com", {"transport": "direct_http", "needs_js_render": False})
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _r: httpx.Response(406, text="no"))
    ) as client:
        rows = await ops.fetch_and_extract_pages(
            ["https://shop.example.com/p/r-100"],
            domain_memory=mem,
            client=client,
            playwright_fallback=True,
            headed_fallback=False,
            runtime=detect_runtime(override_mode="harness", browser_backend="playwright_mcp"),
        )
    assert rows[0]["fetched"] is True
    assert rows[0]["transport"] == "playwright_direct"
    assert (mem.get("shop.example.com") or {}).get("needs_js_render") is True


def test_product_label_takes_precedence_over_url_candidate():
    url = "https://example.org/product/al-05-2/"
    page = '<h1>AL05</h1><div class="product_meta"><span class="sku">AL-05</span></div>'
    result = extract_compact_page_evidence(url, page)
    assert result["sku"] == "AL-05" and not result["sku_from_url"]
    spaced = extract_compact_page_evidence(url, page.replace("AL-05", "DL-30 PAR30"))
    assert spaced["sku"] == "DL-30 PAR30"
    result = extract_compact_page_evidence(url, "<h1>AL05</h1>")
    assert result["sku"] is None and result["url_sku_candidate"] == "AL-05-2"


def test_section_heading_is_not_a_product_name():
    for heading in ("FEATURES & BENEFITS", "Product Description:", "Dimensions:"):
        page = f"<title>Transceiver</title><h1>{heading}</h1>"
        evidence = extract_compact_page_evidence("https://example.org/p", page)
        assert evidence["product_name"] == "Transceiver"


@pytest.mark.asyncio
async def test_parallel_extraction_and_explicit_override(tmp_path: Path) -> None:
    import asyncio

    active = peak = 0

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal active, peak
        active += 1
        peak = max(active, peak)
        await asyncio.sleep(0)
        active -= 1
        return httpx.Response(200, text="<h1>Example relay</h1>")

    urls = [f"https://store.example/p/{n}" for n in range(12)]
    memory = DomainMemory(tmp_path / "profiles.json")
    memory.upsert("store.example", {"transport": "direct_http"})
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        await fetch_and_extract_pages(urls, domain_memory=memory, client=client)
        assert peak == len(urls)
        peak = 0
        await fetch_and_extract_pages(urls, domain_memory=memory, client=client, concurrency=3)
        assert peak == 3


@pytest.mark.asyncio
async def test_retry_after_and_adaptive_timeout() -> None:
    from catalog_skills.rate_limit import RateLimit, retry_after

    timeouts = []

    def handler(request: httpx.Request) -> httpx.Response:
        timeouts.append(request.extensions["timeout"]["read"])
        if len(timeouts) == 1:
            raise httpx.ReadTimeout("slow")
        return httpx.Response(429, headers={"Retry-After": "600"})

    rate = RateLimit()
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler), timeout=3) as client:
        await rate.get(client, "https://store.example/")
    assert timeouts == [3, 6]
    assert list(rate.deadlines) == ["store.example"]
    assert retry_after("600") == 600
