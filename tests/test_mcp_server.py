"""Tests for the zero-LangGraph `catalog-skills-mcp` server (stdio + Streamable HTTP)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import httpx
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from catalog_skills.etim_taxonomy import EtimTaxonomyIndex
from catalog_skills.mcp_server import (
    _validate_public_http_url,
    build_http_app,
    create_skills_mcp_server,
)
from catalog_skills.runtime_env import detect_runtime

REPO_ROOT = Path(__file__).resolve().parents[1]


def _parse_tool_json(result: Any) -> Any:
    """Extract JSON payload from FastMCP `call_tool` return value."""
    content = result[0] if isinstance(result, tuple) else result
    if isinstance(content, list) and content:
        text = getattr(content[0], "text", None)
        if isinstance(text, str):
            return json.loads(text)
    if isinstance(result, tuple) and len(result) > 1 and isinstance(result[1], dict):
        return result[1].get("result", result[1])
    return content


def test_validate_public_http_url_blocks_ssrf_and_credentials() -> None:
    assert _validate_public_http_url("satco.com") == "https://satco.com"
    assert _validate_public_http_url("https://www.satco.com/p/1") == "https://www.satco.com/p/1"
    for bad in [
        "",
        "file:///etc/passwd",
        "http://127.0.0.1:8000/secret",
        "http://localhost/admin",
        "http://169.254.169.254/latest/meta-data/",
        "http://192.0.2.1/internal",
        "https://example-user@public.example/item",
    ]:
        with pytest.raises(ValueError):
            _validate_public_http_url(bad)
    assert _validate_public_http_url("http://127.0.0.1:8011/x", allow_private=True) == (
        "http://127.0.0.1:8011/x"
    )


@pytest.mark.asyncio
async def test_mcp_server_tools_resources_prompts_and_queues(tmp_path: Path) -> None:
    submitted: list[tuple[str, dict[str, Any]]] = []
    released: list[str] = []
    gathered: list[str] = []

    def _catalog_handler(req: httpx.Request) -> httpx.Response:
        path = req.url.path
        if path == "/example/taxonomy/tasks/next":
            return httpx.Response(
                200,
                json={
                    "unit": {"id": 42, "kind": "classify"},
                    "instructions": "Classify.",
                    "response_schema": {"type": "object"},
                    "clusters": [
                        {
                            "cluster_id": 7,
                            "samples": ["R1 | 20A Duplex Receptacle"],
                            "candidates": ["EC000125 Socket outlet"],
                        }
                    ],
                },
            )
        if path == "/example/taxonomy/tasks/42/submit":
            submitted.append((path, json.loads(req.content.decode())))
            return httpx.Response(200, json={"accepted": 1, "dropped": 0})
        if path == "/example/taxonomy/tasks/42/release":
            released.append(path)
            return httpx.Response(200, json={"released": True})
        if path == "/example/inventory/tasks/next":
            return httpx.Response(
                200,
                json={
                    "item": {
                        "id": 99,
                        "kind": "audit",
                        "payload": {
                            "stage": "pilot",
                            "sample": [{"ref": 5001, "url": "https://vendor.example/p/r1"}],
                        },
                    }
                },
            )
        if path == "/example/inventory/tasks/99/result":
            submitted.append((path, json.loads(req.content.decode())))
            return httpx.Response(200, json={"passes": True})
        if path == "/example/inventory/tasks/99/release":
            released.append(path)
            return httpx.Response(200, json={"released": True})
        if path == "/example/inventory/stages":
            return httpx.Response(
                200,
                json={
                    "rows": [
                        {"slug": "paid-brand", "blocking_stage": "image_recapture"},
                        {"slug": "acme-lighting", "blocking_stage": "pdf_backfill"},
                    ]
                },
            )
        if path == "/example/inventory/jobs":
            return httpx.Response(200, json={"runs": []})
        if path.endswith("/gather"):
            gathered.append(path)
            return httpx.Response(200, json={"run_id": 777})
        return httpx.Response(404)

    def _public_web_handler(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nSitemap: https://vendor.example/sm.xml")
        if req.url.path == "/p/r1":
            return httpx.Response(
                200,
                text=(
                    "<html><head><title>R1 20A Duplex Receptacle</title></head>"
                    "<body><h1>R1 20A Duplex Receptacle</h1>"
                    "<table><tr><th>Amperage</th><td>20 A</td></tr></table></body></html>"
                ),
            )
        return httpx.Response(404)

    taxonomy = EtimTaxonomyIndex(
        classes=[
            {
                "id": "EC000125",
                "description": "Socket outlet",
                "group": "Installation switches/plugs",
                "synonyms": ["duplex receptacle"],
            }
        ]
    )
    rt = detect_runtime(
        override_mode="harness",
        browser_backend="none",
        is_tty=True,
        has_python_playwright=False,
        has_npx=False,
    )

    async with httpx.AsyncClient(transport=httpx.MockTransport(_public_web_handler)) as pub_client:
        server = create_skills_mcp_server(
            runtime=rt,
            domain_memory_path=tmp_path / "domain-profiles.json",
            taxonomy_index=taxonomy,
            catalog_base_url="https://catalog.test",
            catalog_token="tok",
            catalog_transport=httpx.MockTransport(_catalog_handler),
            page_http_client=pub_client,
        )

        # Tool, resource, and prompt inventory
        tools = await server.list_tools()
        tool_names = {t.name for t in tools}
        assert {
            "runtime_info",
            "list_skills",
            "get_skill_instructions",
            "probe_domain",
            "fetch_and_extract",
            "domain_memory_lookup",
            "etim_shortlist",
            "etim_claim_unit",
            "etim_validate_and_submit",
            "etim_release_unit",
            "catalog_work_claim",
            "catalog_work_validate_and_submit",
            "catalog_work_release",
            "catalog_gather_plan",
        }.issubset(tool_names)

        resources = await server.list_resources()
        assert any(str(r.uri) == "skill://index" for r in resources)
        index_contents = await server.read_resource("skill://index")
        assert "etim-classify" in index_contents[0].content

        prompt = await server.get_prompt("skill_playbook", {"skill_name": "etim-classify"})
        assert "etim-classify" in prompt.messages[0].content.text

        # Runtime & skill discovery tools
        rt_info = _parse_tool_json(await server.call_tool("runtime_info", {}))
        assert rt_info["runtime"]["mode"] == "harness"
        assert "catalog-recon" in rt_info["skills"]

        # Scraping + domain memory persistence
        extracted = _parse_tool_json(
            await server.call_tool(
                "fetch_and_extract",
                {"urls": ["https://vendor.example/p/r1"], "playwright_fallback": False},
            )
        )
        assert extracted["count"] == 1
        assert extracted["pages"][0]["specifications"]["Amperage"] == "20 A"

        mem = _parse_tool_json(
            await server.call_tool("domain_memory_lookup", {"domain": "vendor.example"})
        )
        assert mem["domain"] == "vendor.example"
        assert mem["profile"]["transport"] == "direct_http"

        # Lexical ETIM shortlist
        shortlist = _parse_tool_json(
            await server.call_tool(
                "etim_shortlist",
                {"product_name": "20A Duplex Receptacle", "industry": "electrical"},
            )
        )
        assert shortlist["count"] == 1
        assert shortlist["candidates"][0].startswith("EC000125")

        # ETIM claim -> reject bad proposal locally -> submit valid proposal -> release
        unit = _parse_tool_json(await server.call_tool("etim_claim_unit", {"worker": "etim-mcp-1"}))
        assert unit["unit"]["id"] == 42

        bad_sub = _parse_tool_json(
            await server.call_tool(
                "etim_validate_and_submit",
                {
                    "unit": unit,
                    "proposal": {
                        "decisions": [
                            {
                                "cluster_id": 7,
                                "class_id": "EC999999",
                                "confidence": 0.9,
                                "rationale": "Invented class not in shortlist.",
                            }
                        ]
                    },
                    "worker": "etim-mcp-1",
                },
            )
        )
        assert bad_sub["submitted"] is False
        assert bad_sub["validation"]["ok"] is False

        ok_sub = _parse_tool_json(
            await server.call_tool(
                "etim_validate_and_submit",
                {
                    "unit": unit,
                    "proposal": {
                        "decisions": [
                            {
                                "cluster_id": 7,
                                "class_id": "EC000125",
                                "confidence": 0.95,
                                "rationale": "20A duplex receptacle matches Socket outlet.",
                            }
                        ]
                    },
                    "worker": "etim-mcp-1",
                },
            )
        )
        assert ok_sub["submitted"] is True
        assert ok_sub["response"]["accepted"] == 1

        # Catalog audit claim (auto-fetches live evidence!) + validate + submit
        audit_job = _parse_tool_json(
            await server.call_tool(
                "catalog_work_claim",
                {"worker": "audit-mcp-1", "kind": "audit", "fetch_audit_pages": True},
            )
        )
        sample0 = audit_job["item"]["payload"]["sample"][0]
        assert sample0["live_evidence"]["specifications"]["Amperage"] == "20 A"

        audit_sub = _parse_tool_json(
            await server.call_tool(
                "catalog_work_validate_and_submit",
                {
                    "job": audit_job,
                    "proposal": {
                        "summary": "Verified 1/1 sampled product pages match stored data.",
                        "observations": [
                            {
                                "ref": 5001,
                                "url": "https://vendor.example/p/r1",
                                "fetched": True,
                                "page_kind": "product",
                                "name": "R1 20A Duplex Receptacle",
                                "part_numbers": ["R1"],
                                "has_image": False,
                                "specs": {"Amperage": "20 A"},
                            }
                        ],
                    },
                    "worker": "audit-mcp-1",
                },
            )
        )
        assert audit_sub["submitted"] is True
        assert audit_sub["response"]["passes"] is True

        # Catalog gather plan (dry-run vs execute)
        gather_plan = _parse_tool_json(
            await server.call_tool("catalog_gather_plan", {"execute": False})
        )
        assert gather_plan["executed"] is False
        assert gathered == []
        assert gather_plan["plan"]["selected"][0]["slug"] == "acme-lighting"

        gather_exec = _parse_tool_json(
            await server.call_tool("catalog_gather_plan", {"execute": True})
        )
        assert gather_exec["executed"] is True
        assert len(gathered) == 1

        # Releases
        await server.call_tool("etim_release_unit", {"unit_id": 42, "worker": "etim-mcp-1"})
        await server.call_tool("catalog_work_release", {"item_id": 99, "worker": "audit-mcp-1"})
        assert "/example/taxonomy/tasks/42/release" in released
        assert "/example/inventory/tasks/99/release" in released


@pytest.mark.asyncio
async def test_streamable_http_health_auth_and_mcp_jsonrpc(tmp_path: Path) -> None:
    rt = detect_runtime(
        override_mode="server",
        browser_backend="none",
        is_tty=False,
        has_python_playwright=False,
        has_npx=False,
    )
    server = create_skills_mcp_server(
        runtime=rt,
        domain_memory_path=tmp_path / "domain-profiles.json",
        host="127.0.0.1",
        port=8765,
    )
    http_app = build_http_app(server, api_key="example", runtime=rt)

    async with server.session_manager.run():
        transport = httpx.ASGITransport(app=http_app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://127.0.0.1:8765"
        ) as client:
            health = await client.get("/health")
            assert health.status_code == 200
            assert health.json()["runtime_mode"] == "server"

            # Missing or wrong Bearer token rejected with 401
            unauth = await client.post(
                "/mcp",
                headers={"Accept": "application/json, text/event-stream"},
                json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            )
            assert unauth.status_code == 401

            # Authorized MCP initialize + tools/list + tools/call
            headers = {
                "Authorization": "Bearer example",
                "Accept": "application/json, text/event-stream",
            }
            init_resp = await client.post(
                "/mcp",
                headers=headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2025-03-26",
                        "capabilities": {},
                        "clientInfo": {"name": "pytest", "version": "1.0"},
                    },
                },
            )
            assert init_resp.status_code == 200
            assert init_resp.json()["result"]["serverInfo"]["name"] == "catalog-skills"

            call_resp = await client.post(
                "/mcp",
                headers=headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "runtime_info", "arguments": {}},
                },
            )
            assert call_resp.status_code == 200
            payload = json.loads(call_resp.json()["result"]["content"][0]["text"])
            assert payload["runtime"]["mode"] == "server"


@pytest.mark.asyncio
async def test_stdio_mcp_handshake_and_tool_call() -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "catalog_skills.mcp_server", "--transport", "stdio", "--dry-run"],
        cwd=str(REPO_ROOT),
    )
    async with (
        stdio_client(params) as (read, write),
        ClientSession(read, write) as session,
    ):
        init = await session.initialize()
        assert init.serverInfo.name == "catalog-skills"
        tools = await session.list_tools()
        assert any(t.name == "fetch_and_extract" for t in tools.tools)
        res = await session.call_tool("runtime_info", {})
        data = json.loads(res.content[0].text)
        assert data["dry_run"] is True
        assert "etim-classify" in data["skills"]


@pytest.mark.asyncio
async def test_etim_shortlist_loads_from_disk_taxonomy_cache(tmp_path: Path) -> None:
    cache_file = tmp_path / "etim-taxonomy.json"
    cache_file.write_text(
        json.dumps({
            "classes": [
                {
                    "class_id": "EC000125",
                    "description": "Socket outlet",
                    "group": "Domestic switching devices",
                    "synonyms": ["duplex receptacle", "tamper resistant outlet"],
                }
            ]
        }),
        encoding="utf-8",
    )
    server = create_skills_mcp_server(
        taxonomy_cache_path=cache_file,
        domain_memory_path=tmp_path / "domains.json",
    )
    out = _parse_tool_json(
        await server.call_tool(
            "etim_shortlist",
            {"product_name": "20A Tamper-Resistant Duplex Receptacle", "limit": 5},
        )
    )
    assert out["count"] == 1
    assert out["candidates"][0].startswith("EC000125")

