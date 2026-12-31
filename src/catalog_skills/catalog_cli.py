"""Shared CLI entrypoints invoked by `.agents/skills/catalog-*/scripts/*.py`."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

import httpx

from .catalog_ops import (
    extract_compact_page_evidence,
    plan_free_gather,
    probe_free_platform,
    summarize_criteria_delta,
)
from .client import CatalogClient, CatalogValidationError
from .store import RunStore
from .validators import check_pilot_sample, validate_catalog_audit, validate_recon_config

_FETCH_UA = "CatalogAudit/1.0"


def _require_prefix(worker: str, prefix: str) -> None:
    if not worker.startswith(prefix):
        raise ValueError(f"Worker name {worker!r} must start with {prefix!r} for isolation")


# ── catalog-audit ───────────────────────────────────────────────────


async def _audit_claim_and_fetch(args: argparse.Namespace) -> int:
    _require_prefix(args.worker, "audit-")
    store = RunStore(args.run_dir)
    async with CatalogClient(base_url=args.base_url, dry_run=False) as client:
        job = await client.claim_catalog_work(args.worker, kind="audit")
    if not job.get("item"):
        print(json.dumps(job, indent=2))
        return 0
    item_id = int(job["item"]["id"])
    job_path = store.save_json(f"units/audit-{item_id}-job.json", job)
    sample = (job["item"].get("payload") or {}).get("sample") or []

    pages_summary: list[dict[str, Any]] = []
    async with httpx.AsyncClient(
        headers={"User-Agent": _FETCH_UA}, timeout=20.0, follow_redirects=True
    ) as http:
        for idx, entry in enumerate(sample):
            url = str(entry.get("url") or "").strip()
            ref = str(entry.get("ref") or f"item-{idx}")
            if not url:
                continue
            try:
                resp = await http.get(url)
                evidence = extract_compact_page_evidence(str(resp.url), resp.text)
                evidence["ref"] = ref
                evidence["http_status"] = resp.status_code
                evidence["fetched"] = resp.is_success
            except httpx.HTTPError as exc:
                evidence = {"ref": ref, "url": url, "fetched": False, "error": str(exc)}
            ev_path = store.save_json(f"pages/audit-{item_id}-{ref}.json", evidence)
            pages_summary.append({
                "ref": ref,
                "url": url,
                "fetched": evidence.get("fetched", False),
                "evidence_path": str(ev_path),
            })

    store.append_progress(f"Claimed blind audit {item_id} ({len(pages_summary)} live URLs fetched)")
    print(
        json.dumps(
            {
                "item_id": item_id,
                "manufacturer": (job.get("context") or {}).get("slug"),
                "job_path": str(job_path),
                "submit_to": job.get("submit_to"),
                "pages": pages_summary,
            },
            indent=2,
        )
    )
    return 0


async def _audit_validate_and_submit(args: argparse.Namespace) -> int:
    _require_prefix(args.worker, "audit-")
    store = RunStore(args.run_dir)
    job = json.loads(args.job_file.read_text(encoding="utf-8"))
    proposal = json.loads(args.proposal_file.read_text(encoding="utf-8"))
    item_id = int(job["item"]["id"])
    verdict = validate_catalog_audit(job, proposal)
    val_path = store.save_json(f"units/audit-{item_id}-validation.json", verdict.to_dict())
    if not verdict.ok:
        payload = {
            "status": "validation_failed",
            "validation_path": str(val_path),
            **verdict.to_dict(),
        }
        print(json.dumps(payload, indent=2), file=sys.stderr)
        return 2
    if args.validate_only:
        payload = {"status": "valid", "validation_path": str(val_path), **verdict.to_dict()}
        print(json.dumps(payload, indent=2))
        return 0
    async with CatalogClient(base_url=args.base_url, dry_run=args.dry_run) as client:
        try:
            receipt = await client.submit_catalog_work(item_id, args.worker, proposal)
        except CatalogValidationError as exc:
            err = {"status": "server_422", "detail": exc.detail}
            print(json.dumps(err, indent=2), file=sys.stderr)
            return 2
        if args.dry_run and args.release_on_dry_run:
            receipt["released"] = await client.release_catalog_work(item_id, args.worker)
    receipt_path = store.save_json(f"units/audit-{item_id}-receipt.json", receipt)
    store.metrics.record(
        skill="catalog-audit",
        item_id=item_id,
        model=args.model,
        accepted=verdict.valid_count,
        dropped=verdict.invalid_count,
        status="dry_run" if args.dry_run else "submitted",
    )
    out = {"status": "ok", "receipt_path": str(receipt_path), "receipt": receipt}
    print(json.dumps(out, indent=2))
    return 0


# ── catalog-gather (0 LLM tokens) ───────────────────────────────────


async def _gather_run(args: argparse.Namespace) -> int:
    store = RunStore(args.run_dir)
    slugs = [s.strip() for s in args.slugs.split(",") if s.strip()] if args.slugs else None
    async with CatalogClient(base_url=args.base_url, dry_run=args.dry_run) as client:
        before_pipeline = await client.get_pipeline(
            blocked_only=True, industry=args.industry, limit=args.limit
        )
        runs = await client.list_runs(limit=100)
        plan = plan_free_gather(
            before_pipeline,
            runs,
            slugs=slugs,
            max_runs=args.max_runs,
            max_live_runs=args.max_live_runs,
        )
        store.save_json("gather-plan.json", plan)
        if plan["blocked_by_cap"]:
            print(json.dumps({"status": "blocked_by_concurrency_cap", **plan}, indent=2))
            return 0
        if args.dry_run or not plan["selected"]:
            status = "dry_run" if args.dry_run else "nothing_free"
            print(json.dumps({"status": status, **plan}, indent=2))
            return 0

        async def launch(target: dict[str, Any]) -> dict[str, Any]:
            slug = target["slug"]
            stage = target["blocking_stage"]
            started = await client.start_gather(slug, mode="full", stages=[stage])
            entry: dict[str, Any] = {"slug": slug, "stage": stage, "started": started}
            run_id = started.get("run_id") or started.get("id")
            if args.wait and isinstance(run_id, int):
                entry["final"] = await client.wait_run(run_id)
            return entry

        launched = await asyncio.gather(*(launch(target) for target in plan["selected"]))

        after_pipeline = await client.get_pipeline(
            blocked_only=False, industry=args.industry, limit=args.limit
        )

    before_by_slug = {str(r.get("slug")): r for r in (before_pipeline.get("rows") or [])}
    after_by_slug = {str(r.get("slug")): r for r in (after_pipeline.get("rows") or [])}
    deltas = {
        item["slug"]: summarize_criteria_delta(
            before_by_slug.get(item["slug"]), after_by_slug.get(item["slug"])
        )
        for item in launched
    }
    report = {
        "status": "ok",
        "live_runs_before": plan["live_runs"],
        "launched": launched,
        "deltas": deltas,
    }
    store.save_json("gather-report.json", report)
    store.metrics.record(
        skill="catalog-gather",
        item_id=",".join(i["slug"] for i in launched) or "none",
        model="deterministic",
        accepted=len(launched),
        status="ok",
    )
    print(json.dumps(report, indent=2))
    return 0


# ── catalog-recon ───────────────────────────────────────────────────


async def _recon_claim_and_probe(args: argparse.Namespace) -> int:
    _require_prefix(args.worker, "recon-")
    store = RunStore(args.run_dir)
    async with CatalogClient(base_url=args.base_url, dry_run=False) as client:
        job = await client.claim_catalog_work(args.worker, kind="recon")
    if not job.get("item"):
        print(json.dumps(job, indent=2))
        return 0
    item_id = int(job["item"]["id"])
    ctx = job.get("context") or {}
    domain = str(ctx.get("domain") or "").strip()
    probe = await probe_free_platform(domain) if domain else {"recommended_strategy": "unknown"}
    job_path = store.save_json(f"units/recon-{item_id}-job.json", job)
    probe_path = store.save_json(f"units/recon-{item_id}-probe.json", probe)
    store.append_progress(
        f"Claimed recon {item_id} ({ctx.get('slug')}) -> probe={probe.get('recommended_strategy')}"
    )
    print(
        json.dumps(
            {
                "item_id": item_id,
                "slug": ctx.get("slug"),
                "domain": domain,
                "job_path": str(job_path),
                "probe_path": str(probe_path),
                "probe": probe,
            },
            indent=2,
        )
    )
    return 0


async def _recon_pilot_and_check(args: argparse.Namespace) -> int:
    store = RunStore(args.run_dir)
    config_yaml = args.config_file.read_text(encoding="utf-8")
    cfg_verdict = validate_recon_config(config_yaml)
    if not cfg_verdict.ok:
        err = {"status": "config_rejected", **cfg_verdict.to_dict()}
        print(json.dumps(err, indent=2), file=sys.stderr)
        return 2
    if args.dry_run:
        ok = {"status": "dry_run_config_valid", "slug": args.slug, **cfg_verdict.to_dict()}
        print(json.dumps(ok, indent=2))
        return 0
    async with CatalogClient(base_url=args.base_url, dry_run=False) as client:
        saved = await client.put_manufacturer_config(args.slug, {"config_yaml": config_yaml})
        started = await client.start_scrape(args.slug, mode="pilot")
        run_id = int(started.get("run_id") or started["id"])
        final = await client.wait_run(run_id)
        sample_resp = await client.get_run_sample(run_id)
    rows = sample_resp if isinstance(sample_resp, list) else (
        sample_resp.get("products") or sample_resp.get("rows") or sample_resp.get("sample") or []
    )
    pilot_verdict = check_pilot_sample(rows)
    out = {
        "slug": args.slug,
        "pilot_run_id": run_id,
        "run_status": final.get("status"),
        "config_saved": saved,
        "sample_count": len(rows),
        "pilot_check": pilot_verdict.to_dict(),
    }
    store.save_json(f"units/pilot-{args.slug}-{run_id}.json", out)
    if not pilot_verdict.ok or final.get("status") != "succeeded":
        print(json.dumps({"status": "pilot_failed", **out}, indent=2), file=sys.stderr)
        return 2
    print(json.dumps({"status": "pilot_passed", **out}, indent=2))
    return 0


async def _recon_submit(args: argparse.Namespace) -> int:
    _require_prefix(args.worker, "recon-")
    store = RunStore(args.run_dir)
    if args.release:
        async with CatalogClient(base_url=args.base_url, dry_run=False) as client:
            receipt = await client.release_catalog_work(args.item_id, args.worker)
        store.append_progress(f"Released recon {args.item_id}")
        print(json.dumps(receipt, indent=2))
        return 0
    proposal = json.loads(args.proposal_file.read_text(encoding="utf-8"))
    async with CatalogClient(base_url=args.base_url, dry_run=args.dry_run) as client:
        receipt = await client.submit_catalog_work(args.item_id, args.worker, proposal)
        if args.dry_run and args.release_on_dry_run:
            receipt["released"] = await client.release_catalog_work(args.item_id, args.worker)
    store.save_json(f"units/recon-{args.item_id}-receipt.json", receipt)
    store.metrics.record(
        skill="catalog-recon",
        item_id=args.item_id,
        model=args.model,
        accepted=1,
        status="dry_run" if args.dry_run else "submitted",
    )
    print(json.dumps(receipt, indent=2))
    return 0


# ── CLI routers ─────────────────────────────────────────────────────


def run_audit_claim_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Claim next blind audit job and fetch live URLs.")
    p.add_argument("--worker", required=True, help="Worker name (must start with 'audit-')")
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--base-url", default=None)
    return asyncio.run(_audit_claim_and_fetch(p.parse_args(argv)))


def run_audit_submit_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Validate and submit blind audit observations.")
    p.add_argument("--job-file", type=Path, required=True)
    p.add_argument("--proposal-file", type=Path, required=True)
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--worker", default="audit-skills-1")
    p.add_argument("--model", default=None)
    p.add_argument("--base-url", default=None)
    p.add_argument("--validate-only", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--release-on-dry-run", action="store_true")
    return asyncio.run(_audit_validate_and_submit(p.parse_args(argv)))


def run_gather_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Free gather with optional limits.")
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--slugs", default=None, help="Optional comma-separated manufacturer slugs")
    p.add_argument("--industry", default=None)
    p.add_argument("--limit", type=int)
    p.add_argument("--max-runs", type=int)
    p.add_argument("--max-live-runs", type=int)
    p.add_argument("--wait", action="store_true", help="Poll /runs/{id}/wait until finished")
    p.add_argument("--dry-run", action="store_true", help="Plan only, launch nothing")
    p.add_argument("--base-url", default=None)
    return asyncio.run(_gather_run(p.parse_args(argv)))


def run_recon_claim_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Claim next recon job and probe free platforms.")
    p.add_argument("--worker", required=True, help="Worker name (must start with 'recon-')")
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--base-url", default=None)
    return asyncio.run(_recon_claim_and_probe(p.parse_args(argv)))


def run_recon_pilot_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Validate free config, save, pilot, and check collisions."
    )
    p.add_argument("--slug", required=True)
    p.add_argument("--config-file", type=Path, required=True)
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--base-url", default=None)
    return asyncio.run(_recon_pilot_and_check(p.parse_args(argv)))


def run_recon_submit_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Submit or release a recon work item.")
    p.add_argument("--item-id", type=int, required=True)
    p.add_argument("--worker", required=True, help="Worker name (must start with 'recon-')")
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--proposal-file", type=Path, default=None)
    p.add_argument("--release", action="store_true")
    p.add_argument("--model", default=None)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--release-on-dry-run", action="store_true")
    p.add_argument("--base-url", default=None)
    args = p.parse_args(argv)
    if not args.release and args.proposal_file is None:
        p.error("--proposal-file is required unless --release is passed")
    return asyncio.run(_recon_submit(args))
