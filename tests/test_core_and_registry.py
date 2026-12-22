"""Offline unit tests for skill discovery, lean_view cache, client guards, and stateless retries."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

from catalog_skills.client import CatalogClient, CatalogValidationError
from catalog_skills.eval_runner import StatelessSkillCaller
from catalog_skills.registry import default_skills_dir, discover_skills, load_skill_body
from catalog_skills.store import RunStore
from catalog_skills.validators import validate_etim_classify

REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_discover_skills_reads_frontmatter_and_symlink_matches() -> None:
    skills_dir = default_skills_dir(REPO_ROOT)
    discovered = discover_skills(skills_dir)
    expected = {
        "etim-classify",
        "etim-mapping",
        "etim-sheets",
        "catalog-audit",
        "catalog-gather",
        "catalog-recon",
    }
    assert expected.issubset(discovered.keys())
    for name in expected:
        assert discovered[name].description
        body = load_skill_body(name, skills_dir)
        assert "## Procedure" in body

    claude_link = REPO_ROOT / ".claude" / "skills"
    assert claude_link.is_symlink()
    assert claude_link.resolve() == skills_dir.resolve()


def test_skills_tools_imports_zero_langgraph() -> None:
    proc = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import sys, catalog_skills, catalog_skills.client, "
                "catalog_skills.etim_cli, catalog_skills.catalog_cli, "
                "catalog_skills.eval_runner, catalog_skills.playwright_fetch, "
                "catalog_skills.etim_taxonomy, catalog_skills.etim_shortlist, "
                "catalog_skills.skills_worker, catalog_skills.mcp_server; "
                "assert not any(m.startswith('langgraph') for m in sys.modules)"
            ),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr


def test_run_store_hydrates_lean_view_and_records_metrics(tmp_path: Path) -> None:
    store = RunStore(tmp_path / "run-1")
    unit1 = json.loads((FIXTURES / "etim_classify_unit1.json").read_text(encoding="utf-8"))
    unit2_lean = json.loads(
        (FIXTURES / "etim_classify_unit2_lean.json").read_text(encoding="utf-8")
    )

    h1 = store.hydrate_etim_unit(unit1)
    assert h1["instructions"] == unit1["instructions"]
    h2 = store.hydrate_etim_unit(unit2_lean)
    assert h2["instructions"] == unit1["instructions"]
    assert h2["response_schema"] == unit1["response_schema"]
    assert (store.cache_dir / "kinds" / "classify.json").is_file()

    store.metrics.record(
        skill="etim-classify",
        item_id=1001,
        model="google/gemini-3.1-flash-lite",
        input_tokens=450,
        cached_tokens=200,
        output_tokens=90,
        cost_usd=0.00012,
        accepted=2,
    )
    reloaded = RunStore(tmp_path / "run-1").metrics.summary()
    assert reloaded["unit_count"] == 1
    assert reloaded["input_tokens"] == 450
    assert reloaded["cached_tokens"] == 200
    assert reloaded["cost_usd"] == pytest.approx(0.00012)


@pytest.mark.asyncio
async def test_client_dry_run_skips_submit_and_lease_releases_on_error() -> None:
    seen: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path))
        if request.url.path.endswith("/release"):
            return httpx.Response(200, json={"released": True})
        if request.url.path.endswith("/submit"):
            return httpx.Response(422, json={"detail": "bad shape"})
        return httpx.Response(200, json={"ok": True})

    transport = httpx.MockTransport(handler)
    async with CatalogClient(
        base_url="https://catalog.example",
        token="example",
        dry_run=True,
        transport=transport,
    ) as client:
        res = await client.submit_etim_unit(1001, "etim-skills-1", {"decisions": []})
        assert res["dry_run"] is True
        assert ("POST", "/example/taxonomy/tasks/1001/submit") not in seen

        with pytest.raises(RuntimeError, match="boom"):
            async with client.etim_lease(1001, "etim-skills-1", release_reason="crash"):
                raise RuntimeError("boom")
        assert ("POST", "/example/taxonomy/tasks/1001/release") in seen

    async with CatalogClient(
        base_url="https://catalog.example",
        token="example",
        dry_run=False,
        transport=transport,
    ) as live_client:
        with pytest.raises(CatalogValidationError):
            await live_client.submit_etim_unit(1001, "etim-skills-1", {"decisions": []})


def test_client_rejects_non_https_remote_url() -> None:
    with pytest.raises(ValueError, match="HTTPS"):
        CatalogClient(base_url="http://catalog.example", token="tok")


@pytest.mark.asyncio
async def test_stateless_caller_retries_once_and_escalates_model() -> None:
    unit = json.loads((FIXTURES / "etim_classify_unit1.json").read_text(encoding="utf-8"))
    ref = unit.pop("_reference_answer")
    calls: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content.decode("utf-8"))
        calls.append(payload)
        # Ensure every call is stateless single-turn (system + user only).
        assert len(payload["messages"]) == 2
        if len(calls) == 1:
            bad = {
                "decisions": [
                    {
                        "cluster_id": 42,
                        "class_id": "EC999999",
                        "confidence": 0.9,
                        "rationale": "hallucinated class",
                    }
                ]
            }
            return httpx.Response(
                200,
                json={
                    "choices": [{"message": {"content": json.dumps(bad)}}],
                    "usage": {"prompt_tokens": 300, "completion_tokens": 60, "cost": 0.0001},
                },
            )
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": json.dumps(ref)}}],
                "usage": {
                    "prompt_tokens": 350,
                    "completion_tokens": 80,
                    "prompt_tokens_details": {"cached_tokens": 200},
                    "cost": 0.0005,
                },
            },
        )

    async with StatelessSkillCaller(
        model="google/gemini-3.1-flash-lite",
        escalate_model="anthropic/claude-sonnet-4.6",
        api_key="test-key",
        transport=httpx.MockTransport(handler),
    ) as caller:
        res = await caller.decide_with_retry(
            skill_body=load_skill_body("etim-classify", default_skills_dir(REPO_ROOT)),
            unit=unit,
            validate_fn=validate_etim_classify,
        )

    assert len(calls) == 2
    assert calls[0]["model"] == "google/gemini-3.1-flash-lite"
    assert calls[1]["model"] == "anthropic/claude-sonnet-4.6"
    assert res.retries == 1
    assert res.validation.ok
    assert res.cached_tokens == 200
    assert res.cost_usd == pytest.approx(0.0006)


async def test_decide_etim_classify_renumbers_ids_and_strips_candidate_text() -> None:
    from catalog_skills.skills_worker import decide_etim_classify

    unit = json.loads((FIXTURES / "etim_classify_unit1.json").read_text(encoding="utf-8"))
    ref = unit.pop("_reference_answer")
    real_ids = [c["cluster_id"] for c in unit["clusters"]]
    seen_ids: list[list[int]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent = json.loads(json.loads(request.content)["messages"][1]["content"])
        seen_ids.append([c["cluster_id"] for c in sent["clusters"]])
        # Model answers with local ids and echoes the whole candidate line.
        decisions = [
            {**d, "cluster_id": i, "class_id": f"{d['class_id']} Some class [Group]"}
            if d.get("class_id")
            else {**d, "cluster_id": i}
            for i, d in enumerate(ref["decisions"], 1)
        ]
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": json.dumps({"decisions": decisions})}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5},
            },
        )

    async with StatelessSkillCaller(
        model="m", api_key="k", transport=httpx.MockTransport(handler)
    ) as caller:
        res = await decide_etim_classify(caller, skill_body="body", unit=unit)

    assert seen_ids == [list(range(1, len(real_ids) + 1))]
    assert res.validation.ok, res.validation.errors
    assert [d["cluster_id"] for d in res.proposal["decisions"]] == real_ids
    assert [d["class_id"] for d in res.proposal["decisions"]] == [
        d["class_id"] for d in ref["decisions"]
    ]
