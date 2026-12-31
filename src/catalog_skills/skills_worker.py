"""Headless server-mode queue worker executing `.agents/skills/` statelessly (zero LangGraph).

Polls Catalog's existing `/example/taxonomy/tasks/*` and `/example/inventory/tasks/*` queues:
- `etim-classify` (with optional pass-2 `what_it_is` re-retrieval & low-confidence escalation)
- `etim-mapping`
- `etim-sheets`
- `catalog-audit` (live page fetch using server-mode browser/egress profile)
- `catalog-gather` (0 LLM tokens, skips paid stages)
- `recon` jobs are released cleanly with `escalate_to_harness` so an interactive harness
  (Claude/Codex/AGY with Playwright MCP) handles one-time site onboarding.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import signal
import tempfile
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import Any

import httpx

from .catalog_ops import fetch_and_extract_pages, plan_free_gather
from .client import CatalogClient
from .etim_shortlist import build_hint_pass2_unit, merge_pass2_decisions
from .etim_taxonomy import EtimTaxonomyIndex, default_taxonomy_cache, load_or_sync_taxonomy
from .eval_runner import EvalCallResult, StatelessSkillCaller
from .registry import default_skills_dir, load_skill_body
from .runtime_env import RuntimeProfile, detect_runtime
from .store import RunStore
from .validators import (
    ValidationResult,
    normalize_class_ids,
    salvage_etim_classify,
    validate_catalog_audit,
    validate_etim_classify,
    validate_etim_mapping,
    validate_etim_sheet,
)

_ETIM_KIND_TO_SKILL = {
    "classify": ("etim-classify", validate_etim_classify),
    "mapping": ("etim-mapping", validate_etim_mapping),
    "sheet": ("etim-sheets", validate_etim_sheet),
}


@dataclass
class WorkerJobReport:
    queue: str
    skill: str
    item_id: int | str
    status: str
    model: str | None = None
    retries: int = 0
    pass2_clusters: int = 0
    escalated_clusters: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float | None = None
    elapsed_s: float = 0.0
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "event": "job_finished",
            "queue": self.queue,
            "skill": self.skill,
            "item_id": self.item_id,
            "status": self.status,
            "model": self.model or "deterministic",
            "retries": self.retries,
            "pass2_clusters": self.pass2_clusters,
            "escalated_clusters": self.escalated_clusters,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cost_usd": round(self.cost_usd, 6) if self.cost_usd is not None else None,
            "elapsed_s": round(self.elapsed_s, 2),
            "error": self.error,
        }


def _load_full_skill_prompt(skill_name: str, skills_dir: Path | None = None) -> str:
    body = load_skill_body(skill_name, skills_dir=skills_dir)
    if skill_name == "etim-classify":
        root = (skills_dir or default_skills_dir()).resolve()
        ref = root / "etim-classify" / "references" / "scope-guidance.md"
        if ref.is_file():
            body = f"{body}\n\n## Scope Guidance\n{ref.read_text(encoding='utf-8').strip()}"
    return body


def _load_optional_taxonomy_index(taxonomy_path: Path | None = None) -> EtimTaxonomyIndex | None:
    path = taxonomy_path or default_taxonomy_cache()
    if not path.is_file():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    classes = raw.get("classes") if isinstance(raw, dict) else raw
    if isinstance(classes, list) and classes:
        return EtimTaxonomyIndex(classes)
    return None


async def decide_etim_classify(
    caller: StatelessSkillCaller, *, skill_body: str, unit: dict[str, Any]
) -> EvalCallResult:
    """Classify with clusters renumbered 1..k for the call, then mapped back.

    Models miscount sparse ids (e.g. a 28-37 subset) and shift decisions by one cluster.
    """
    clusters = list(unit.get("clusters") or [])
    real_ids = [int(c["cluster_id"]) for c in clusters]
    local_unit = {
        **unit,
        "clusters": [{**c, "cluster_id": i} for i, c in enumerate(clusters, 1)],
    }

    def _validate(u: dict[str, Any], proposal: dict[str, Any]) -> ValidationResult:
        normalize_class_ids(proposal)
        return validate_etim_classify(u, proposal)

    res = await caller.decide_with_retry(
        skill_body=skill_body, unit=local_unit, validate_fn=_validate
    )
    for d in res.proposal.get("decisions") or []:
        local_id = d.get("cluster_id") if isinstance(d, dict) else None
        if isinstance(local_id, int) and 1 <= local_id <= len(real_ids):
            d["cluster_id"] = real_ids[local_id - 1]
    res.validation = validate_etim_classify(unit, res.proposal)
    return res


async def enhance_etim_classify(
    unit: dict[str, Any],
    res: EvalCallResult,
    skill_body: str,
    *,
    caller: StatelessSkillCaller | None,
    taxonomy_index: EtimTaxonomyIndex | None = None,
    escalate_caller: StatelessSkillCaller | None = None,
    escalate_below: float = 0.85,
) -> tuple[dict[str, Any], ValidationResult, int, int, int, int, float | None]:
    """Run optional pass-2 `what_it_is` re-retrieval and `< escalate_below` escalation."""
    proposal = dict(res.proposal)
    validation = res.validation
    if not validation.ok:
        proposal = salvage_etim_classify(unit, proposal)
        validation = validate_etim_classify(unit, proposal)
    active_unit = unit
    in_tok, out_tok = res.input_tokens, res.output_tokens
    cost = res.cost_usd
    pass2_count = 0
    escalated_count = 0

    # 1. Pass-2 `what_it_is` hint re-retrieval for `null` clusters when taxonomy is cached.
    if caller is not None and taxonomy_index is not None:
        p2_unit = build_hint_pass2_unit(
            unit, proposal, taxonomy_index, retry_below=escalate_below
        )
        if p2_unit.get("clusters"):
            pass2_count = len(p2_unit["clusters"])
            p2_res = await decide_etim_classify(
                caller, skill_body=skill_body, unit=p2_unit
            )
            in_tok += p2_res.input_tokens
            out_tok += p2_res.output_tokens
            if p2_res.cost_usd is not None:
                cost = (cost or 0.0) + p2_res.cost_usd
            if p2_res.validation.ok:
                proposal = merge_pass2_decisions(proposal, p2_res.proposal)
                # Build unioned candidate view so validation accepts pass-2 candidates too.
                p2_cands = {
                    int(c["cluster_id"]): list(c.get("candidates") or [])
                    for c in p2_unit["clusters"]
                }
                active_unit = {
                    **unit,
                    "clusters": [
                        {
                            **c,
                            "candidates": list(
                                dict.fromkeys([
                                    *(c.get("candidates") or []),
                                    *p2_cands.get(int(c["cluster_id"]), []),
                                ])
                            ),
                        }
                        for c in (unit.get("clusters") or [])
                    ],
                }
                validation = validate_etim_classify(active_unit, proposal)

    # 2. Optional stronger-model escalation for low-confidence decisions.
    if escalate_caller is not None and validation.ok:
        clusters_by_id = {
            int(c["cluster_id"]): c for c in (active_unit.get("clusters") or [])
        }
        low_ids = [
            int(d["cluster_id"])
            for d in (proposal.get("decisions") or [])
            if isinstance(d, dict)
            and d.get("class_id") is not None
            and float(d.get("confidence") or 0.0) < escalate_below
            and int(clusters_by_id.get(int(d["cluster_id"]), {}).get("product_count", 1)) >= 1
        ]
        if low_ids:
            esc_unit = {
                **active_unit,
                "clusters": [clusters_by_id[cid] for cid in low_ids if cid in clusters_by_id],
            }
            escalated_count = len(esc_unit["clusters"])
            esc_res = await decide_etim_classify(
                escalate_caller, skill_body=skill_body, unit=esc_unit
            )
            in_tok += esc_res.input_tokens
            out_tok += esc_res.output_tokens
            if esc_res.cost_usd is not None:
                cost = (cost or 0.0) + esc_res.cost_usd
            if esc_res.validation.ok:
                esc_map = {
                    int(d["cluster_id"]): d for d in (esc_res.proposal.get("decisions") or [])
                }
                proposal = {
                    "decisions": [
                        esc_map.get(int(d["cluster_id"]), d)
                        for d in (proposal.get("decisions") or [])
                    ]
                }
                validation = validate_etim_classify(active_unit, proposal)

    return proposal, validation, pass2_count, escalated_count, in_tok, out_tok, cost


class SkillsWorker:
    """Stateless async queue worker backed by `.agents/skills/` and Catalog HTTP APIs."""

    def __init__(
        self,
        *,
        client: CatalogClient,
        caller: StatelessSkillCaller | None = None,
        escalate_caller: StatelessSkillCaller | None = None,
        worker_name: str = "skills-worker-1",
        audit_worker_name: str | None = None,
        runtime: RuntimeProfile | None = None,
        skills_dir: Path | None = None,
        taxonomy_index: EtimTaxonomyIndex | None = None,
        escalate_below: float = 0.85,
        playwright_fallback: bool = False,
        proxy: str | None = None,
        page_http_client: httpx.AsyncClient | None = None,
        dry_run: bool = False,
    ) -> None:
        self.client = client
        self.caller = caller
        self.escalate_caller = escalate_caller
        self.worker_name = worker_name
        resolved_audit = audit_worker_name or (
            worker_name if worker_name.startswith("audit-") else f"audit-{worker_name}"
        )
        if not resolved_audit.startswith("audit-"):
            raise ValueError("audit_worker_name must start with 'audit-'")
        self.audit_worker_name = resolved_audit
        self.runtime = runtime or detect_runtime(override_mode="server")
        self.skills_dir = skills_dir or default_skills_dir()
        self.taxonomy_index = taxonomy_index
        self.escalate_below = escalate_below
        self.playwright_fallback = playwright_fallback
        self.proxy = proxy
        self.page_http_client = page_http_client
        self.dry_run = dry_run
        self._stop_event = asyncio.Event()
        self._prompt_cache: dict[str, str] = {}

    def request_stop(self) -> None:
        self._stop_event.set()

    def _skill_prompt(self, skill_name: str) -> str:
        if skill_name not in self._prompt_cache:
            self._prompt_cache[skill_name] = _load_full_skill_prompt(
                skill_name, skills_dir=self.skills_dir
            )
        return self._prompt_cache[skill_name]

    async def _run_etim_classify_enhancements(
        self,
        unit: dict[str, Any],
        res: EvalCallResult,
        skill_body: str,
    ) -> tuple[dict[str, Any], ValidationResult, int, int, int, int, float | None]:
        return await enhance_etim_classify(
            unit,
            res,
            skill_body,
            caller=self.caller,
            taxonomy_index=self.taxonomy_index,
            escalate_caller=self.escalate_caller,
            escalate_below=self.escalate_below,
        )

    async def process_one_etim(
        self, store: RunStore, *, kind: str | None = None
    ) -> WorkerJobReport | None:
        """Claim and process a single ETIM work unit (`classify`, `mapping`, or `sheet`)."""
        if self.caller is None:
            raise RuntimeError("StatelessSkillCaller is required to process ETIM units")
        started = perf_counter()
        raw = await self.client.claim_etim_unit(worker=self.worker_name, kind=kind)
        unit_meta = raw.get("unit")
        if not isinstance(unit_meta, dict) or unit_meta.get("id") is None:
            return None

        unit_id = int(unit_meta["id"])
        unit_kind = str(unit_meta.get("kind") or kind or "classify").lower()
        if unit_kind not in _ETIM_KIND_TO_SKILL:
            await self.client.release_etim_unit(
                unit_id, self.worker_name, reason=f"unsupported_kind:{unit_kind}"
            )
            return WorkerJobReport(
                queue="etim",
                skill=unit_kind,
                item_id=unit_id,
                status="released_unsupported",
                elapsed_s=perf_counter() - started,
            )

        skill_name, validator = _ETIM_KIND_TO_SKILL[unit_kind]
        async with self.client.etim_lease(
            unit_id, self.worker_name, release_reason="worker_aborted"
        ) as lease:
            unit = store.hydrate_etim_unit(raw)
            body = self._skill_prompt(skill_name)
            if unit_kind == "classify":
                res = await decide_etim_classify(self.caller, skill_body=body, unit=unit)
            else:
                res = await self.caller.decide_with_retry(
                    skill_body=body, unit=unit, validate_fn=validator
                )
            proposal = res.proposal
            validation = res.validation
            pass2_n = 0
            esc_n = 0
            in_tok, out_tok, cost = res.input_tokens, res.output_tokens, res.cost_usd
            if unit_kind == "classify":
                (
                    proposal,
                    validation,
                    pass2_n,
                    esc_n,
                    in_tok,
                    out_tok,
                    cost,
                ) = await self._run_etim_classify_enhancements(unit, res, body)

            if not validation.ok:
                return WorkerJobReport(
                    queue="etim",
                    skill=skill_name,
                    item_id=unit_id,
                    status="validation_failed",
                    model=res.model,
                    retries=res.retries,
                    pass2_clusters=pass2_n,
                    escalated_clusters=esc_n,
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    cost_usd=cost,
                    elapsed_s=perf_counter() - started,
                    error="; ".join(validation.errors[:3]),
                )

            if self.dry_run:
                # Lease auto-releases cleanly on exit when dry_run=True.
                status = "dry_run_valid"
            else:
                await self.client.submit_etim_unit(unit_id, self.worker_name, proposal)
                lease["submitted"] = True
                status = "submitted"

            store.metrics.record(
                skill=skill_name,
                item_id=unit_id,
                model=res.model,
                input_tokens=in_tok,
                output_tokens=out_tok,
                cost_usd=cost,
                retries=res.retries,
                accepted=validation.valid_count,
                status=status,
            )
            return WorkerJobReport(
                queue="etim",
                skill=skill_name,
                item_id=unit_id,
                status=status,
                model=res.model,
                retries=res.retries,
                pass2_clusters=pass2_n,
                escalated_clusters=esc_n,
                input_tokens=in_tok,
                output_tokens=out_tok,
                cost_usd=cost,
                elapsed_s=perf_counter() - started,
            )

    async def process_one_catalog_audit(self, store: RunStore) -> WorkerJobReport | None:
        """Claim and execute a single blind `catalog-audit` item using server-mode fetching."""
        if self.caller is None:
            raise RuntimeError("StatelessSkillCaller is required to process catalog-audit items")
        started = perf_counter()
        job = await self.client.claim_catalog_work(worker=self.audit_worker_name, kind="audit")
        item = job.get("item")
        if not isinstance(item, dict) or item.get("id") is None:
            return None

        item_id = int(item["id"])
        item_kind = str(item.get("kind") or "audit").lower()
        async with self.client.catalog_lease(item_id, self.audit_worker_name) as lease:
            if item_kind != "audit":
                return WorkerJobReport(
                    queue="catalog",
                    skill=f"catalog-{item_kind}",
                    item_id=item_id,
                    status="escalate_to_harness",
                    elapsed_s=perf_counter() - started,
                    error=(
                        "Only blind audit runs unattended in server mode; "
                        "recon belongs in harness"
                    ),
                )

            sample = (item.get("payload") or {}).get("sample") or []
            urls = [str(s["url"]) for s in sample if isinstance(s, dict) and s.get("url")]
            pages = await fetch_and_extract_pages(
                urls,
                fetch_primary_pdf=False,
                proxy=self.proxy,
                playwright_fallback=self.playwright_fallback,
                runtime=self.runtime,
                client=self.page_http_client,
            )
            by_url = {str(p.get("requested_url") or p.get("url")): p for p in pages}
            enriched_sample = [
                {
                    **entry,
                    "live_evidence": by_url.get(str(entry.get("url") or ""), {"fetched": False}),
                }
                for entry in sample
                if isinstance(entry, dict)
            ]
            unit_for_llm = {
                **job,
                "item": {
                    **item,
                    "payload": {**(item.get("payload") or {}), "sample": enriched_sample},
                },
            }
            body = self._skill_prompt("catalog-audit")
            res = await self.caller.decide_with_retry(
                skill_body=body,
                unit=unit_for_llm,
                validate_fn=validate_catalog_audit,
            )
            if not res.validation.ok:
                return WorkerJobReport(
                    queue="catalog",
                    skill="catalog-audit",
                    item_id=item_id,
                    status="validation_failed",
                    model=res.model,
                    retries=res.retries,
                    input_tokens=res.input_tokens,
                    output_tokens=res.output_tokens,
                    cost_usd=res.cost_usd,
                    elapsed_s=perf_counter() - started,
                    error="; ".join(res.validation.errors[:3]),
                )

            if self.dry_run:
                status = "dry_run_valid"
            else:
                await self.client.submit_catalog_work(
                    item_id, self.audit_worker_name, res.proposal
                )
                lease["submitted"] = True
                status = "submitted"

            store.metrics.record(
                skill="catalog-audit",
                item_id=item_id,
                model=res.model,
                input_tokens=res.input_tokens,
                output_tokens=res.output_tokens,
                cost_usd=res.cost_usd,
                retries=res.retries,
                accepted=res.validation.valid_count,
                status=status,
            )
            return WorkerJobReport(
                queue="catalog",
                skill="catalog-audit",
                item_id=item_id,
                status=status,
                model=res.model,
                retries=res.retries,
                input_tokens=res.input_tokens,
                output_tokens=res.output_tokens,
                cost_usd=res.cost_usd,
                elapsed_s=perf_counter() - started,
            )

    async def run_catalog_gather_cycle(self, *, max_runs: int | None = None) -> WorkerJobReport:
        """Deterministic 0-token gather cycle."""
        started = perf_counter()
        pipeline = await self.client.get_pipeline(blocked_only=True)
        runs = await self.client.list_runs(limit=100)
        plan = plan_free_gather(pipeline, runs, max_runs=max_runs)
        triggered = len(plan["selected"])
        if not self.dry_run:
            await asyncio.gather(*(
                self.client.start_gather(item["slug"], mode="full", stages=item["stages"])
                for item in plan["selected"]
            ))
        return WorkerJobReport(
            queue="catalog",
            skill="catalog-gather",
            item_id=f"cycle-{triggered}",
            status="dry_run_planned" if self.dry_run else "triggered",
            model=None,
            elapsed_s=perf_counter() - started,
        )

    async def run_loop(
        self,
        *,
        queues: tuple[str, ...] = ("etim", "audit"),
        max_jobs: int | None = None,
        poll_seconds: float = 5.0,
        max_backoff_seconds: float = 60.0,
        once: bool = False,
    ) -> list[WorkerJobReport]:
        """Run bounded or continuous server worker loop with graceful shutdown."""
        reports: list[WorkerJobReport] = []
        backoff = max(0.1, poll_seconds)
        tmp_root = Path(self.runtime.run_dir_root)
        tmp_root.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(dir=tmp_root, prefix="worker-") as tmp_dir:
            store = RunStore(Path(tmp_dir))

            async def run_queue(q: str) -> WorkerJobReport | None:
                try:
                    if q == "etim":
                        return await self.process_one_etim(store)
                    if q == "audit":
                        return await self.process_one_catalog_audit(store)
                    if q == "gather":
                        return await self.run_catalog_gather_cycle()
                except Exception as exc:
                    return WorkerJobReport(
                        queue=q, skill=q, item_id="error", status="error",
                        error=f"{type(exc).__name__}: {exc}",
                    )
                return None

            while not self._stop_event.is_set():
                did_work = False
                pending = list(dict.fromkeys(queues))
                while pending and not self._stop_event.is_set():
                    room = len(pending) if max_jobs is None else max_jobs - len(reports)
                    if room <= 0:
                        break
                    wave, pending = pending[:room], pending[room:]
                    for report in await asyncio.gather(*(run_queue(q) for q in wave)):
                        if report is not None:
                            did_work |= report.status != "error"
                            reports.append(report)
                            print(json.dumps(report.to_dict(), ensure_ascii=False), flush=True)
                            if report.status != "error":
                                backoff = max(0.1, poll_seconds)
                if once or (max_jobs is not None and len(reports) >= max_jobs):
                    break
                if not did_work:
                    with contextlib.suppress(TimeoutError):
                        await asyncio.wait_for(self._stop_event.wait(), timeout=backoff)
                    backoff = min(max_backoff_seconds, backoff * 2.0)
        return reports


def run_worker_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Headless server worker for `.agents/skills/` queues.")
    p.add_argument("--queues", default="etim,audit", help="Comma-separated: etim,audit,gather")
    p.add_argument("--worker", default="skills-worker-1")
    p.add_argument("--audit-worker", default=None)
    p.add_argument("--model", default="google/gemini-2.5-flash-lite")
    p.add_argument("--escalate-model", default=None)
    p.add_argument("--escalate-below", type=float, default=0.85)
    p.add_argument("--runtime-mode", default=None, choices=["server", "harness"])
    p.add_argument(
        "--browser-backend",
        default="auto",
        choices=["auto", "python_playwright", "playwright_mcp", "none"],
    )
    p.add_argument("--playwright-fallback", action="store_true")
    p.add_argument("--proxy", default=None)
    p.add_argument("--base-url", default=None)
    p.add_argument("--max-jobs", type=int, default=None)
    p.add_argument("--poll-seconds", type=float, default=5.0)
    p.add_argument("--once", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)

    runtime = detect_runtime(
        override_mode=args.runtime_mode,
        browser_backend=args.browser_backend,
    )
    queues = tuple(q.strip() for q in args.queues.split(",") if q.strip())

    async def _run() -> int:
        taxonomy = _load_optional_taxonomy_index()
        if taxonomy is None and "etim" in queues:
            # Pass-2 re-retrieval needs the taxonomy; sync it once from Catalog.
            try:
                taxonomy = EtimTaxonomyIndex(await load_or_sync_taxonomy(base_url=args.base_url))
            except (RuntimeError, ValueError, httpx.HTTPError) as exc:
                print(json.dumps({"event": "taxonomy_unavailable", "error": str(exc)}), flush=True)
        print(
            json.dumps({"event": "worker_start", "runtime": runtime.to_dict(), "queues": queues}),
            flush=True,
        )
        need_llm = any(q in {"etim", "audit"} for q in queues)
        async with contextlib.AsyncExitStack() as stack:
            client = await stack.enter_async_context(
                CatalogClient(base_url=args.base_url, dry_run=args.dry_run)
            )
            caller = (
                await stack.enter_async_context(
                    StatelessSkillCaller(model=args.model, escalate_model=args.escalate_model)
                )
                if need_llm
                else None
            )
            esc_caller = (
                await stack.enter_async_context(StatelessSkillCaller(model=args.escalate_model))
                if (need_llm and args.escalate_model)
                else None
            )
            worker = SkillsWorker(
                client=client,
                caller=caller,
                escalate_caller=esc_caller,
                worker_name=args.worker,
                audit_worker_name=args.audit_worker,
                runtime=runtime,
                taxonomy_index=taxonomy,
                escalate_below=args.escalate_below,
                playwright_fallback=args.playwright_fallback,
                proxy=args.proxy,
                dry_run=args.dry_run,
            )
            loop = asyncio.get_running_loop()
            for sig in (signal.SIGINT, signal.SIGTERM):
                with contextlib.suppress(NotImplementedError):
                    loop.add_signal_handler(sig, worker.request_stop)
            await worker.run_loop(
                queues=queues,
                max_jobs=args.max_jobs,
                poll_seconds=args.poll_seconds,
                once=args.once,
            )
        return 0

    return asyncio.run(_run())
