"""Tests for `server` vs `harness` runtime detection, dual Playwright, and `SkillsWorker`."""

from __future__ import annotations

import json
import sys
import types
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from catalog_skills.client import CatalogClient
from catalog_skills.etim_shortlist import build_hint_pass2_unit
from catalog_skills.etim_taxonomy import EtimTaxonomyIndex
from catalog_skills.eval_runner import StatelessSkillCaller
from catalog_skills.playwright_fetch import (
    DirectPlaywrightFetcher,
    PlaywrightHtmlFetcher,
    PlaywrightMcpFetcher,
    _playwright_proxy_dict,
)
from catalog_skills.runtime_env import detect_runtime
from catalog_skills.skills_worker import SkillsWorker
from catalog_skills.store import RunStore


def test_detect_runtime_server_vs_harness_and_overrides() -> None:
    srv = detect_runtime(
        env={"RENDER": "true", "CATALOG_BASE_URL": "https://api.example.com"},
        is_tty=False,
        has_python_playwright=True,
        has_npx=True,
    )
    assert srv.mode == "server"
    assert srv.detected_by == "server_env:RENDER"
    assert srv.browser_backend == "python_playwright"
    assert srv.llm_mode == "stateless_api"
    assert srv.memory_backend == "catalog_api"
    assert srv.pdf_use_proxy is False

    harn = detect_runtime(
        env={"CLAUDECODE": "1"},
        is_tty=True,
        has_python_playwright=True,
        has_npx=True,
    )
    assert harn.mode == "harness"
    assert harn.detected_by == "harness_env:CLAUDECODE"
    assert harn.browser_backend == "playwright_mcp"
    assert harn.llm_mode == "harness_session"
    assert harn.memory_backend == "local_file"
    assert harn.pdf_use_proxy is True

    # Explicit override beats server env signals.
    forced = detect_runtime(
        override_mode="harness",
        browser_backend="playwright_mcp",
        env={"RENDER": "true"},
        is_tty=False,
        has_python_playwright=True,
        has_npx=True,
    )
    assert forced.mode == "harness"
    assert forced.detected_by == "override:arg"
    assert forced.browser_backend == "playwright_mcp"

    # Server without python playwright falls back cleanly to npx MCP or none.
    srv_fallback = detect_runtime(
        env={"KUBERNETES_SERVICE_HOST": "192.0.2.1"},
        is_tty=False,
        has_python_playwright=False,
        has_npx=False,
    )
    assert srv_fallback.mode == "server"
    assert srv_fallback.browser_backend == "none"


@pytest.mark.asyncio
async def test_direct_playwright_fetcher_and_auto_dispatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pdict = _playwright_proxy_dict("http://u1:p1@203.0.113.5:8080")
    assert pdict == {"server": "http://203.0.113.5:8080", "username": "u1", "password": "p1"}

    events: dict[str, Any] = {"aborted": [], "continued": [], "closed": False}

    class _FakePage:
        url = "https://maker.example/rendered"

        async def goto(self, url: str, **_kw: Any) -> None:
            events["goto"] = url

        async def content(self) -> str:
            return (
                "<html><body><h1>Rendered Product</h1>"
                "<table><tr><th>V</th><td>120V</td></tr></table></body></html>"
            )

        async def close(self) -> None:
            events["page_closed"] = True

    class _FakeContext:
        async def route(self, _pattern: str, handler: Any) -> None:
            class _Req:
                def __init__(self, rtype: str) -> None:
                    self.resource_type = rtype

            class _Route:
                def __init__(self, rtype: str) -> None:
                    self.request = _Req(rtype)

                async def abort(self) -> None:
                    events["aborted"].append(self.request.resource_type)

                async def continue_(self) -> None:
                    events["continued"].append(self.request.resource_type)

            await handler(_Route("image"))
            await handler(_Route("font"))
            await handler(_Route("document"))

        async def new_page(self) -> _FakePage:
            return _FakePage()

        async def close(self) -> None:
            events["context_closed"] = True

    class _FakeBrowser:
        async def new_context(self, **kw: Any) -> _FakeContext:
            events["context_kw"] = kw
            return _FakeContext()

        async def close(self) -> None:
            events["browser_closed"] = True

    class _FakeChromium:
        async def launch(self, **kw: Any) -> _FakeBrowser:
            events["launch_kw"] = kw
            return _FakeBrowser()

    class _FakePwCM:
        async def __aenter__(self) -> Any:
            return types.SimpleNamespace(chromium=_FakeChromium())

        async def __aexit__(self, *_exc: object) -> None:
            events["closed"] = True

    fake_async_api = types.ModuleType("playwright.async_api")
    fake_async_api.async_playwright = lambda: _FakePwCM()  # type: ignore[attr-defined]
    fake_pkg = types.ModuleType("playwright")
    monkeypatch.setitem(sys.modules, "playwright", fake_pkg)
    monkeypatch.setitem(sys.modules, "playwright.async_api", fake_async_api)

    srv_rt = detect_runtime(
        override_mode="server", has_python_playwright=True, has_npx=True, is_tty=False
    )
    async with PlaywrightHtmlFetcher(
        proxy="203.0.113.5:8080:u1:p1", runtime=srv_rt
    ) as fetcher:
        assert isinstance(fetcher._impl, DirectPlaywrightFetcher)
        final_url, html = await fetcher.fetch_html("https://maker.example/p/1", wait_seconds=0)

    assert final_url == "https://maker.example/rendered"
    assert "Rendered Product" in html
    assert events["launch_kw"]["proxy"]["server"] == "http://203.0.113.5:8080"
    assert events["aborted"] == ["image", "font"]
    assert events["continued"] == ["document"]
    assert events["closed"] is True

    # Harness profile selects PlaywrightMcpFetcher without launching it.
    harn_rt = detect_runtime(
        override_mode="harness", has_python_playwright=True, has_npx=True, is_tty=True
    )
    h_fetcher = PlaywrightHtmlFetcher(runtime=harn_rt)
    assert h_fetcher.active_backend == "playwright_mcp"
    assert PlaywrightMcpFetcher.backend_name == "playwright_mcp"


@pytest.mark.asyncio
async def test_skills_worker_runs_etim_pass2_escalation_audit_gather_and_recon_guard(
    tmp_path: Path,
) -> None:
    taxonomy = EtimTaxonomyIndex([
        {
            "class_id": "EC000125",
            "description": "Socket outlet",
            "synonyms": ["Duplex receptacle"],
            "group": "Domestic switching devices",
        },
        {
            "class_id": "EC004966",
            "description": "Profile for light ribbon/-hose/-strip",
            "synonyms": ["Aluminum LED channel", "LED strip profile"],
            "group": "Luminaires",
        },
    ])

    submitted: list[tuple[str, dict[str, Any]]] = []
    released: list[str] = []
    gathered: list[dict[str, Any]] = []
    etim_claimed = False
    audit_calls = 0

    def _catalog_handler(req: httpx.Request) -> httpx.Response:
        nonlocal etim_claimed, audit_calls
        path = req.url.path
        if path == "/example/taxonomy/tasks/next":
            if etim_claimed:
                return httpx.Response(200, json={"unit": None})
            etim_claimed = True
            return httpx.Response(
                200,
                json={
                    "unit": {"id": 101, "kind": "classify"},
                    "instructions": "Classify clusters using served candidates only.",
                    "response_schema": {
                        "type": "object",
                        "properties": {"decisions": {"type": "array"}},
                    },
                    "clusters": [
                        {
                            "cluster_id": 1,
                            "product_count": 5,
                            "samples": [{"sku": "R1", "name": "20A Duplex Receptacle"}],
                            "candidates": ["EC000125 Socket outlet [Domestic switching devices]"],
                        },
                        {
                            "cluster_id": 2,
                            "product_count": 3,
                            "samples": [{"sku": "CH1", "name": "Deep Aluminum Channel"}],
                            "candidates": ["EC000125 Socket outlet [Domestic switching devices]"],
                        },
                    ],
                },
            )
        if path == "/example/taxonomy/tasks/101/submit":
            submitted.append((path, json.loads(req.content)))
            return httpx.Response(200, json={"accepted": 2})
        if path == "/example/taxonomy/tasks/101/release":
            released.append(path)
            return httpx.Response(200, json={"released": True})
        if path == "/example/inventory/tasks/next":
            audit_calls += 1
            if audit_calls == 1:
                return httpx.Response(
                    200,
                    json={
                        "item": {
                            "id": 201,
                            "kind": "audit",
                            "payload": {
                                "sample": [{"ref": "p1", "url": "https://maker.example/p/r1"}]
                            },
                        },
                        "instructions": "Audit sample pages blindly.",
                        "response_schema": {"type": "object"},
                    },
                )
            if audit_calls == 2:
                # Server mode must refuse recon and release for interactive harness.
                return httpx.Response(
                    200,
                    json={"item": {"id": 202, "kind": "recon", "payload": {"slug": "hard-site"}}},
                )
            return httpx.Response(200, json={"item": None})
        if path.endswith("/result"):
            submitted.append((path, json.loads(req.content)))
            return httpx.Response(200, json={"ok": True})
        if path.endswith("/release"):
            released.append(path)
            return httpx.Response(200, json={"released": True})
        if path == "/example/inventory/stages":
            return httpx.Response(
                200,
                json={
                    "rows": [
                        {"slug": "paid-brand", "blocking_stage": "image_recapture"},
                        {"slug": "free-brand", "blocking_stage": "pdf_backfill"},
                    ]
                },
            )
        if path == "/example/inventory/jobs":
            return httpx.Response(200, json={"runs": [{"status": "running"}]})
        if path.endswith("/gather"):
            body = json.loads(req.content)
            gathered.append({"path": path, "body": body})
            return httpx.Response(200, json={"run_id": 500})
        return httpx.Response(404, json={"detail": f"unexpected {path}"})

    def _llm_handler(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content)
        model = body["model"]
        user_msg = body["messages"][1]["content"]
        if "live_evidence" in user_msg:
            content = json.dumps({
                "summary": "Verified R1 duplex receptacle live page.",
                "observations": [
                    {
                        "ref": "p1",
                        "fetched": True,
                        "page_kind": "product",
                        "part_numbers": ["R1"],
                        "has_image": True,
                    }
                ],
            })
        elif "pass1_hint" in user_msg:
            content = json.dumps({
                "decisions": [
                    {
                        "cluster_id": 2,
                        "class_id": "EC004966",
                        "confidence": 0.93,
                        "rationale": "Pass-2 matched aluminum LED strip profile.",
                    }
                ]
            })
        elif model == "strong-model":
            content = json.dumps({
                "decisions": [
                    {
                        "cluster_id": 1,
                        "class_id": "EC000125",
                        "confidence": 0.96,
                        "rationale": "Escalated model confirmed duplex socket outlet.",
                    }
                ]
            })
        else:
            # Pass 1: cluster 1 low confidence (escalate), cluster 2 null (pass-2 hint)
            content = json.dumps({
                "decisions": [
                    {
                        "cluster_id": 1,
                        "class_id": "EC000125",
                        "confidence": 0.72,
                        "rationale": "Likely duplex socket outlet.",
                    },
                    {
                        "cluster_id": 2,
                        "class_id": None,
                        "confidence": 0.2,
                        "rationale": "No channel profile in pass-1 candidates.",
                        "what_it_is": "aluminum LED strip channel profile",
                    },
                ]
            })
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": content}}],
                "usage": {"prompt_tokens": 200, "completion_tokens": 60, "cost": 0.0005},
            },
        )

    def _publisher_handler(_req: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            text=(
                "<html><head><title>R1 20A Receptacle</title></head>"
                "<body><h1>R1 20A Receptacle</h1><img src='/img/r1.jpg' />"
                "<table><tr><th>Amps</th><td>20A</td></tr></table></body></html>"
            ),
        )

    srv_rt = detect_runtime(
        override_mode="server", has_python_playwright=True, has_npx=False, is_tty=False
    )
    async with (
        CatalogClient(
            base_url="https://catalog.test",
            token="tok",
            transport=httpx.MockTransport(_catalog_handler),
        ) as client,
        StatelessSkillCaller(
            model="cheap-model",
            escalate_model="strong-model",
            base_url="https://llm.test/v1",
            api_key="k",
            transport=httpx.MockTransport(_llm_handler),
        ) as caller,
        StatelessSkillCaller(
            model="strong-model",
            base_url="https://llm.test/v1",
            api_key="k",
            transport=httpx.MockTransport(_llm_handler),
        ) as esc_caller,
        httpx.AsyncClient(transport=httpx.MockTransport(_publisher_handler)) as pub_client,
    ):
        worker = SkillsWorker(
            client=client,
            caller=caller,
            escalate_caller=esc_caller,
            worker_name="etim-srv-1",
            audit_worker_name="audit-srv-1",
            runtime=srv_rt,
            taxonomy_index=taxonomy,
            page_http_client=pub_client,
        )
        store = RunStore(tmp_path / "run")

        # 1. ETIM classify: pass-1 -> pass-2 hint re-retrieval -> escalation -> submit
        r_etim = await worker.process_one_etim(store)
        assert r_etim is not None
        assert r_etim.status == "submitted"
        assert r_etim.pass2_clusters == 1
        assert r_etim.escalated_clusters == 1
        etim_sub = dict(submitted)["/example/taxonomy/tasks/101/submit"]["result"]["decisions"]
        by_cid = {d["cluster_id"]: d for d in etim_sub}
        assert by_cid[1]["class_id"] == "EC000125"
        assert by_cid[1]["confidence"] == 0.96
        assert by_cid[2]["class_id"] == "EC004966"

        # 2. Catalog audit: fetches live page + stateless LLM + submit
        r_audit = await worker.process_one_catalog_audit(store)
        assert r_audit is not None
        assert r_audit.status == "submitted"
        assert "/example/inventory/tasks/201/result" in dict(submitted)

        # 3. Recon job in server mode: refused & cleanly released for interactive harness
        r_recon = await worker.process_one_catalog_audit(store)
        assert r_recon is not None
        assert r_recon.status == "escalate_to_harness"
        assert "/example/inventory/tasks/202/release" in released

        # 4. Catalog gather: 0 tokens, skips paid stage, triggers only free stage
        r_gather = await worker.run_catalog_gather_cycle()
        assert r_gather.status == "triggered"
        assert r_gather.model is None
        assert len(gathered) == 1
        assert gathered[0]["path"].endswith("/free-brand/gather")
        assert gathered[0]["body"]["stages"] == ["pdf_backfill"]


@pytest.mark.asyncio
async def test_skills_worker_dry_run_validates_and_releases_without_submitting(
    tmp_path: Path,
) -> None:
    submitted: list[str] = []
    released: list[str] = []

    def _catalog_handler(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/example/taxonomy/tasks/next":
            return httpx.Response(
                200,
                json={
                    "unit": {"id": 303, "kind": "classify"},
                    "instructions": "Classify.",
                    "response_schema": {"type": "object"},
                    "clusters": [
                        {
                            "cluster_id": 1,
                            "samples": [{"sku": "X1", "name": "Duplex Receptacle"}],
                            "candidates": ["EC000125 Socket outlet"],
                        }
                    ],
                },
            )
        if req.url.path.endswith("/submit"):
            submitted.append(req.url.path)
            return httpx.Response(200, json={"accepted": 1})
        if req.url.path.endswith("/release"):
            released.append(req.url.path)
            return httpx.Response(200, json={"released": True})
        return httpx.Response(404)

    def _llm_handler(_req: httpx.Request) -> httpx.Response:
        content = json.dumps({
            "decisions": [
                {
                    "cluster_id": 1,
                    "class_id": "EC000125",
                    "confidence": 0.95,
                    "rationale": "Exact match.",
                }
            ]
        })
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": content}}],
                "usage": {"prompt_tokens": 50, "completion_tokens": 20, "cost": 0.0001},
            },
        )

    async with (
        CatalogClient(
            base_url="https://catalog.test",
            token="tok",
            dry_run=True,
            transport=httpx.MockTransport(_catalog_handler),
        ) as client,
        StatelessSkillCaller(
            model="cheap-model",
            base_url="https://llm.test/v1",
            api_key="k",
            transport=httpx.MockTransport(_llm_handler),
        ) as caller,
    ):
        worker = SkillsWorker(client=client, caller=caller, dry_run=True)
        rep = await worker.process_one_etim(RunStore(tmp_path / "dry"))
        assert rep is not None
        assert rep.status == "dry_run_valid"
        assert submitted == []
        assert released == ["/example/taxonomy/tasks/303/release"]


def test_build_hint_pass2_unit_handles_catalog_string_samples() -> None:
    taxonomy = EtimTaxonomyIndex(
        classes=[
            {
                "id": "EC004966",
                "description": "Profile for light ribbon-/hose/-strip",
                "group": "Luminaires",
                "synonyms": ["aluminum channel", "led strip profile"],
            },
            {
                "id": "EC000125",
                "description": "Socket outlet",
                "group": "Installation switches/plugs",
                "synonyms": ["duplex receptacle"],
            },
        ]
    )
    unit = {
        "unit": {"id": 4, "kind": "classify"},
        "clusters": [
            {
                "cluster_id": 22,
                "category_path": "Linear Lighting > Channels",
                "samples": [
                    "ALU-CH-8FT | Extruded aluminum LED strip channel profile",
                    "ALU-CH-4FT | Recessed tape light extrusion",
                ],
                "candidates": ["EC000125 Socket outlet"],
            }
        ],
    }
    pass1 = {
        "decisions": [
            {
                "cluster_id": 22,
                "class_id": None,
                "confidence": 0.25,
                "rationale": "Need LED channel profile class.",
                "what_it_is": "aluminum LED strip channel profile",
            }
        ]
    }
    pass2 = build_hint_pass2_unit(unit, pass1, taxonomy, limit=5)
    assert pass2 is not None
    assert len(pass2["clusters"]) == 1
    cand_ids = {
        (c["id"] if isinstance(c, dict) else str(c).split()[0])
        for c in pass2["clusters"][0]["candidates"]
    }
    assert "EC004966" in cand_ids



def test_mcp_launch_args_headed_profile_vs_headless_isolated(tmp_path: Path) -> None:
    from catalog_skills.playwright_fetch import mcp_launch_args

    default = mcp_launch_args()
    assert "--headless" in default and "--isolated" in default

    headed = mcp_launch_args(headed=True, user_data_dir=tmp_path / "profile")
    assert "--headless" not in headed and "--isolated" not in headed
    assert headed[headed.index("--user-data-dir") + 1] == str(tmp_path / "profile")


async def test_headed_fetch_waits_for_cloudflare_challenge_to_clear() -> None:
    from types import SimpleNamespace

    from catalog_skills.playwright_fetch import PlaywrightMcpFetcher

    pages = [
        "<html><title>Just a moment...</title></html>",
        "<html><title>Just a moment...</title></html>",
        "<html><h1>Real product</h1></html>",
    ]

    class FakeSession:
        async def call_tool(self, name: str, _args: dict) -> SimpleNamespace:
            if name == "browser_navigate":
                return SimpleNamespace(isError=False, content=[])
            html = pages.pop(0)
            text = json.dumps({"url": "https://x.example/p", "html": html})
            return SimpleNamespace(isError=False, content=[SimpleNamespace(text=text)])

    fetcher = PlaywrightMcpFetcher(headed=True, challenge_wait_seconds=10.0)
    fetcher._session = FakeSession()  # type: ignore[assignment]
    with patch("catalog_skills.playwright_fetch.asyncio.sleep", new=AsyncMock()):
        _url, html = await fetcher.fetch_html("https://x.example/p", wait_seconds=0)
    assert "Real product" in html
    assert pages == []


async def test_headed_fallback_never_runs_in_server_mode(tmp_path: Path) -> None:
    from catalog_skills.catalog_ops import fetch_and_extract_pages
    from catalog_skills.domain_memory import DomainMemory

    mem = DomainMemory(tmp_path / "domain-profiles.json")
    mem.upsert("x.example", {"transport": "playwright_headed", "needs_headed": True})
    rows = await fetch_and_extract_pages(
        ["https://x.example/a", "https://x.example/b"],
        domain_memory=mem,
        playwright_fallback=True,
        runtime=detect_runtime(override_mode="server"),
        headed_fallback=True,
    )
    assert {r["transport"] for r in rows} == {"needs_headed"}
