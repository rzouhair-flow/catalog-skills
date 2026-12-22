"""Shared CLI entrypoints invoked by `.agents/skills/etim-*/scripts/*.py`."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from .client import CatalogClient, CatalogValidationError
from .store import RunStore
from .validators import (
    ValidationResult,
    validate_etim_classify,
    validate_etim_mapping,
    validate_etim_sheet,
)

_VALIDATORS = {
    "classify": validate_etim_classify,
    "mapping": validate_etim_mapping,
    "sheet": validate_etim_sheet,
    "sheets": validate_etim_sheet,
}


def validate_etim_unit(
    kind: str, unit: dict[str, Any], proposal: dict[str, Any]
) -> ValidationResult:
    validator = _VALIDATORS.get(kind)
    if validator is None:
        raise ValueError(f"Unsupported ETIM unit kind: {kind!r}")
    return validator(unit, proposal)


async def _claim(args: argparse.Namespace, kind: str) -> int:
    store = RunStore(args.run_dir)
    async with CatalogClient(base_url=args.base_url, dry_run=False) as client:
        raw = await client.claim_etim_unit(args.worker, kind=kind)
    if not raw.get("unit"):
        print(json.dumps(raw, indent=2))
        return 0
    hydrated = store.hydrate_etim_unit(raw)
    unit_id = hydrated["unit"]["id"]
    raw_path = store.save_json(f"units/{unit_id}-raw.json", raw)
    unit_path = store.save_json(f"units/{unit_id}-hydrated.json", hydrated)
    store.append_progress(f"Claimed ETIM {kind} unit {unit_id} as {args.worker}")
    summary = {
        "unit_id": unit_id,
        "kind": hydrated["unit"].get("kind"),
        "manufacturer": hydrated["unit"].get("manufacturer"),
        "raw_path": str(raw_path),
        "unit_path": str(unit_path),
        "submit_to": hydrated.get("submit_to"),
        "release_to": hydrated.get("release_to"),
        "run": hydrated.get("run"),
    }
    print(json.dumps(summary, indent=2))
    return 0


async def _validate_and_submit(args: argparse.Namespace, kind: str) -> int:
    store = RunStore(args.run_dir)
    unit = json.loads(args.unit_file.read_text(encoding="utf-8"))
    proposal = json.loads(args.proposal_file.read_text(encoding="utf-8"))
    unit_id = int(unit["unit"]["id"])
    verdict = validate_etim_unit(kind, unit, proposal)
    val_path = store.save_json(f"units/{unit_id}-validation.json", verdict.to_dict())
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
            receipt = await client.submit_etim_unit(unit_id, args.worker, proposal)
        except CatalogValidationError as exc:
            err = {"status": "server_422", "detail": exc.detail}
            print(json.dumps(err, indent=2), file=sys.stderr)
            return 2
        if args.dry_run and args.release_on_dry_run:
            receipt["released"] = await client.release_etim_unit(
                unit_id, args.worker, reason="dry-run validation complete"
            )
    receipt_path = store.save_json(f"units/{unit_id}-receipt.json", receipt)
    store.metrics.record(
        skill=f"etim-{kind}",
        item_id=unit_id,
        model=args.model,
        accepted=verdict.valid_count,
        dropped=verdict.invalid_count,
        status="dry_run" if args.dry_run else "submitted",
    )
    store.append_progress(
        f"{'Dry-run validated' if args.dry_run else 'Submitted'} ETIM {kind} unit {unit_id}"
    )
    out = {"status": "ok", "receipt_path": str(receipt_path), "receipt": receipt}
    print(json.dumps(out, indent=2))
    return 0


async def _release(args: argparse.Namespace) -> int:
    store = RunStore(args.run_dir)
    async with CatalogClient(base_url=args.base_url, dry_run=False) as client:
        receipt = await client.release_etim_unit(args.unit_id, args.worker, reason=args.reason)
    store.append_progress(f"Released ETIM unit {args.unit_id}: {args.reason}")
    print(json.dumps(receipt, indent=2))
    return 0


def run_claim_cli(kind: str, argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"Claim next ETIM {kind} unit and hydrate cache.")
    parser.add_argument("--worker", required=True, help="Unique worker name, e.g. etim-skills-1")
    parser.add_argument("--run-dir", type=Path, required=True, help="Local run workspace directory")
    parser.add_argument("--base-url", default=None, help="Override CATALOG_BASE_URL")
    args = parser.parse_args(argv)
    return asyncio.run(_claim(args, kind))


def run_submit_cli(kind: str, argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=f"Validate an ETIM {kind} proposal locally and submit to Catalog."
    )
    parser.add_argument("--unit-file", type=Path, required=True, help="Hydrated unit JSON path")
    parser.add_argument("--proposal-file", type=Path, required=True, help="Proposal JSON path")
    parser.add_argument("--run-dir", type=Path, required=True, help="Local run workspace directory")
    parser.add_argument("--worker", default="etim-skills-1", help="Worker name holding the lease")
    parser.add_argument("--model", default=None, help="Optional model label for metrics.json")
    parser.add_argument("--base-url", default=None, help="Override CATALOG_BASE_URL")
    parser.add_argument("--validate-only", action="store_true", help="Run local validator only")
    parser.add_argument("--dry-run", action="store_true", help="Skip POST /submit")
    parser.add_argument(
        "--release-on-dry-run",
        action="store_true",
        help="Release claimed lease after dry-run validation",
    )
    args = parser.parse_args(argv)
    return asyncio.run(_validate_and_submit(args, kind))


def run_release_cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Release a claimed ETIM work unit.")
    parser.add_argument("--unit-id", type=int, required=True)
    parser.add_argument("--worker", required=True)
    parser.add_argument("--reason", required=True)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--base-url", default=None)
    args = parser.parse_args(argv)
    return asyncio.run(_release(args))
