"""Deterministic ETIM shortlist builder and 1-command batch page extractor."""

from __future__ import annotations

import argparse
import asyncio
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from .catalog_ops import fetch_and_extract_pages
from .client import CatalogClient
from .domain_memory import DEFAULT_DOMAIN_MEMORY_PATH, DomainMemory
from .etim_taxonomy import EtimTaxonomyIndex, default_taxonomy_cache, load_or_sync_taxonomy
from .store import RunStore
from .validators import (
    ValidationResult,
    normalize_class_ids,
    salvage_etim_classify,
    validate_etim_classify,
)

_IDENTITY_SPEC_KEYS = frozenset({
    "type",
    "product type",
    "device type",
    "style",
    "mounting",
    "mounting type",
    "application",
    "base material",
    "hazardous rating(s)",
    "unit type",
    "feature",
    "function",
})


def build_candidate_request_item(
    product: dict[str, Any], industry: str | None = None
) -> dict[str, Any]:
    """Build a Catalog `POST /example/taxonomy/suggestions` item with PDF excerpt."""
    specs = product.get("specifications") or product.get("specs") or {}
    identity_facts = [
        f"{k}: {v}"[:200]
        for k, v in specs.items()
        if str(k).casefold() in _IDENTITY_SPEC_KEYS and v
    ][:6]
    desc_parts = [
        str(product.get("description") or "").strip(),
        str(product.get("pdf_excerpt") or "").strip(),
    ]
    description = " ".join(p for p in desc_parts if p)[:700]
    name = (
        str(product.get("product_name") or product.get("name") or product.get("sku") or "Unknown")
        .strip()[:500]
    )
    return {
        "name": name,
        "description": description,
        "category": str(product.get("category") or "")[:250],
        "subcategory": str(product.get("subcategory") or "")[:250],
        "industry": industry,
        "identity_facts": identity_facts,
        "published": [],
    }


def group_products_into_clusters(
    products: list[dict[str, Any]], *, cluster_by_category: bool = False
) -> list[dict[str, Any]]:
    """Group extracted products into Catalog-style classify clusters."""
    if not cluster_by_category:
        clusters: list[dict[str, Any]] = []
        for idx, prod in enumerate(products, 1):
            clusters.append({
                "cluster_id": int(prod.get("cluster_id") or idx),
                "manufacturer": prod.get("manufacturer") or prod.get("slug") or "",
                "category": prod.get("category") or "",
                "subcategory": prod.get("subcategory") or "",
                "product_count": 1,
                "product_urls": [prod.get("requested_url") or prod.get("url")],
                "samples": [
                    {
                        "sku": prod.get("sku"),
                        "name": prod.get("product_name") or prod.get("name") or prod.get("sku"),
                        "description": prod.get("description") or "",
                        "pdf_excerpt": (prod.get("pdf_excerpt") or "")[:700],
                        "specs_preview": dict(
                            list((prod.get("specifications") or {}).items())[:12]
                        ),
                    }
                ],
                "candidates": list(prod.get("candidates") or []),
            })
        return clusters

    buckets: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for prod in products:
        key = (
            str(prod.get("manufacturer") or prod.get("slug") or ""),
            str(prod.get("category") or ""),
            str(prod.get("subcategory") or ""),
        )
        buckets[key].append(prod)

    clusters = []
    for cid, ((mfr, cat, sub), members) in enumerate(buckets.items(), 1):
        merged_cands: list[str] = []
        seen_cands: set[str] = set()
        for m in members:
            for c in m.get("candidates") or []:
                c_str = (
                    f"{c['class_id']} {c['description']}"
                    + (f" [{c['group']}]" if c.get("group") else "")
                    if isinstance(c, dict) and c.get("class_id")
                    else str(c)
                )
                if c_str not in seen_cands:
                    seen_cands.add(c_str)
                    merged_cands.append(c_str)
        clusters.append({
            "cluster_id": cid,
            "manufacturer": mfr,
            "category": cat,
            "subcategory": sub,
            "product_count": len(members),
            "product_urls": [m.get("requested_url") or m.get("url") for m in members],
            "samples": [
                {
                    "sku": m.get("sku"),
                    "name": m.get("product_name") or m.get("name") or m.get("sku"),
                    "description": m.get("description") or "",
                    "pdf_excerpt": (m.get("pdf_excerpt") or "")[:700],
                    "specs_preview": dict(list((m.get("specifications") or {}).items())[:10]),
                }
                for m in members[:5]
            ],
            "candidates": merged_cands[:25],
        })
    return clusters


async def fetch_catalog_shortlists(
    products: list[dict[str, Any]],
    *,
    industry: str | None = "electrical",
    base_url: str | None = None,
) -> list[list[str]]:
    """Query Catalog `POST /example/taxonomy/suggestions` in batches of 4."""
    shortlists: list[list[str]] = []
    async with CatalogClient(base_url=base_url, dry_run=False) as client:
        for start in range(0, len(products), 4):
            batch = products[start : start + 4]
            payload = {"products": [build_candidate_request_item(p, industry) for p in batch]}
            resp = await client._request(
                "POST", "/example/taxonomy/suggestions", json=payload
            )
            for cand_list in resp.get("products") or []:
                formatted = [
                    f"{c['class_id']} {c['description']}"
                    + (f" [{c['group']}]" if c.get("group") else "")
                    for c in (cand_list or [])
                    if isinstance(c, dict) and c.get("class_id")
                ]
                shortlists.append(formatted)
    return shortlists


async def _run_extract_pages(args: argparse.Namespace) -> int:
    raw = json.loads(args.urls_file.read_text(encoding="utf-8"))
    urls: list[str] = []
    meta_by_url: dict[str, dict[str, Any]] = {}
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, str):
                urls.append(item)
            elif isinstance(item, dict) and item.get("product_url"):
                u = str(item["product_url"])
                urls.append(u)
                meta_by_url[u] = item
    elif isinstance(raw, dict) and isinstance(raw.get("manufacturers"), list):
        for mfr in raw["manufacturers"]:
            for prod in mfr.get("products") or []:
                u = str(prod["product_url"])
                urls.append(u)
                meta_by_url[u] = {
                    "slug": mfr.get("slug"),
                    "manufacturer": mfr.get("name"),
                    "rank": prod.get("rank"),
                    "source_product_id": prod.get("source_product_id"),
                }
    else:
        raise ValueError("Expected JSON list of URLs or blind-inputs object with 'manufacturers'")

    mem = (
        DomainMemory(args.domain_memory)
        if getattr(args, "domain_memory", None) is not None
        else DomainMemory(DEFAULT_DOMAIN_MEMORY_PATH)
    )
    extracted = await fetch_and_extract_pages(
        urls,
        concurrency=args.concurrency,
        fetch_primary_pdf=args.fetch_pdf,
        pdf_excerpt_chars=args.pdf_excerpt_chars,
        proxy=args.proxy,
        playwright_fallback=args.playwright_fallback,
        max_playwright_pages=args.max_playwright,
        domain_memory=mem if not getattr(args, "no_domain_memory", False) else None,
        reprobe_domains=bool(getattr(args, "reprobe", False)),
    )
    for row in extracted:
        req_url = row.get("requested_url") or row.get("url")
        if req_url in meta_by_url:
            row.update({k: v for k, v in meta_by_url[req_url].items() if k not in row})

    store = RunStore(args.run_dir)
    out_path = store.save_json(args.out_name, {"count": len(extracted), "products": extracted})
    fetched_ok = sum(1 for r in extracted if r.get("fetched"))
    with_sku = sum(1 for r in extracted if r.get("sku"))
    with_specs = sum(1 for r in extracted if r.get("specifications"))
    with_pdf = sum(1 for r in extracted if r.get("pdf_excerpt"))
    summary = {
        "out_path": str(out_path),
        "total": len(extracted),
        "fetched_ok": fetched_ok,
        "with_sku": with_sku,
        "with_specs": with_specs,
        "with_pdf_excerpt": with_pdf,
    }
    print(json.dumps(summary, indent=2))
    return 0


def build_hint_pass2_unit(
    pass1_unit: dict[str, Any],
    pass1_proposal: dict[str, Any],
    index: EtimTaxonomyIndex,
    *,
    limit: int = 25,
    industry: str | None = "electrical",
    retry_below: float | None = None,
) -> dict[str, Any]:
    """Build a pass-2 unit from `what_it_is` hints for null picks (and picks below `retry_below`).

    A weak model rarely abstains; it picks the closest wrong candidate. Re-retrieving for
    low-confidence picks lets pass 2 reach classes the pass-1 shortlist never served.
    """
    decisions_by_cid = {
        int(d["cluster_id"]): d
        for d in (pass1_proposal.get("decisions") or [])
        if isinstance(d, dict) and "cluster_id" in d
    }
    pass2_clusters: list[dict[str, Any]] = []
    for cluster in pass1_unit.get("clusters") or []:
        cid = int(cluster["cluster_id"])
        dec = decisions_by_cid.get(cid)
        if not dec:
            continue
        low_conf = retry_below is not None and float(dec.get("confidence") or 0) < retry_below
        if dec.get("class_id") is not None and not low_conf:
            continue
        hint = str(dec.get("what_it_is") or "").strip()
        if not hint:
            continue
        raw_samples = cluster.get("samples") or []
        sample0 = raw_samples[0] if raw_samples else {}
        if isinstance(sample0, dict):
            s_name = sample0.get("name")
            s_desc = sample0.get("description")
            s_specs = sample0.get("specs_preview") or {}
        else:
            s_name = str(sample0)
            s_desc = " ".join(str(x) for x in raw_samples[1:3])
            s_specs = {}
        prod_ctx = {
            "manufacturer": cluster.get("manufacturer") or cluster.get("category"),
            "product_name": s_name,
            "description": s_desc,
            "specifications": s_specs,
        }
        new_cands = index.rank_from_hint(
            hint,
            prod_ctx,
            existing_candidates=list(cluster.get("candidates") or []),
            limit=limit,
            industry=industry,
        )
        updated = dict(cluster)
        updated["pass1_hint"] = hint
        updated["candidates"] = new_cands
        pass2_clusters.append(updated)

    unit_meta = dict(pass1_unit.get("unit") or {})
    unit_meta["shortlist_source"] = f"{unit_meta.get('shortlist_source', 'local')}+hint_pass2"
    return {
        "unit": unit_meta,
        "instructions": pass1_unit.get("instructions") or "",
        "clusters": pass2_clusters,
        "response_schema": pass1_unit.get("response_schema"),
    }


def merge_pass2_decisions(
    pass1_proposal: dict[str, Any], pass2_proposal: dict[str, Any]
) -> dict[str, Any]:
    """Take pass 2 over pass-1 nulls, and over pass-1 picks it beats on confidence."""
    p2_by_cid = {
        int(d["cluster_id"]): d
        for d in (pass2_proposal.get("decisions") or [])
        if isinstance(d, dict) and "cluster_id" in d
    }
    merged: list[dict[str, Any]] = []
    for dec in pass1_proposal.get("decisions") or []:
        cid = int(dec["cluster_id"])
        p2 = p2_by_cid.get(cid)
        if p2 is not None and (
            dec.get("class_id") is None
            or (
                p2.get("class_id") is not None
                and float(p2.get("confidence") or 0) > float(dec.get("confidence") or 0)
            )
        ):
            merged.append(p2)
        else:
            merged.append(dec)
    return {"decisions": merged}


async def _run_shortlist(args: argparse.Namespace) -> int:
    if args.hint_proposal:
        if not args.pass1_unit:
            raise ValueError("--pass1-unit is required when --hint-proposal is provided")
        pass1_unit = json.loads(args.pass1_unit.read_text(encoding="utf-8"))
        pass1_prop = json.loads(args.hint_proposal.read_text(encoding="utf-8"))
        taxonomy = await load_or_sync_taxonomy(
            args.taxonomy_file or default_taxonomy_cache(),
            base_url=args.base_url,
            sql_helper=args.sql_helper,
            force_refresh=args.refresh_taxonomy,
        )
        index = EtimTaxonomyIndex(taxonomy)
        unit = build_hint_pass2_unit(
            pass1_unit,
            pass1_prop,
            index,
            limit=args.candidate_limit,
            industry=args.industry,
        )
        store = RunStore(args.run_dir)
        out_path = store.save_json(args.out_name, unit)
        print(
            json.dumps(
                {
                    "unit_path": str(out_path),
                    "shortlist_source": unit["unit"].get("shortlist_source"),
                    "clusters": len(unit["clusters"]),
                    "with_candidates": sum(1 for c in unit["clusters"] if c.get("candidates")),
                },
                indent=2,
            )
        )
        return 0

    if not args.extracted_file:
        raise ValueError("--extracted-file is required unless --hint-proposal is provided")
    data = json.loads(args.extracted_file.read_text(encoding="utf-8"))
    products = data.get("products") if isinstance(data, dict) else data
    if not isinstance(products, list):
        raise ValueError("extracted_file must contain a list of products or {'products': [...]}")

    if args.fetched_only:
        products = [p for p in products if p.get("fetched", True)]

    source_used = "local_taxonomy"
    if args.candidates_file:
        source_used = "candidates_file"
        cand_data = json.loads(args.candidates_file.read_text(encoding="utf-8"))
        for idx, prod in enumerate(products):
            key = str(prod.get("requested_url") or prod.get("url") or prod.get("sku") or idx + 1)
            if isinstance(cand_data, dict):
                prod["candidates"] = cand_data.get(key) or cand_data.get(str(idx + 1)) or []
            elif isinstance(cand_data, list) and idx < len(cand_data):
                prod["candidates"] = cand_data[idx]
    elif args.use_catalog_api:
        source_used = "catalog_candidates_api"
        shortlists = await fetch_catalog_shortlists(
            products, industry=args.industry, base_url=args.base_url
        )
        for prod, cands in zip(products, shortlists, strict=False):
            prod["candidates"] = cands
    else:
        taxonomy = await load_or_sync_taxonomy(
            args.taxonomy_file or default_taxonomy_cache(),
            base_url=args.base_url,
            sql_helper=args.sql_helper,
            force_refresh=args.refresh_taxonomy,
        )
        index = EtimTaxonomyIndex(taxonomy)
        for prod in products:
            prod["candidates"] = index.rank(
                prod, limit=args.candidate_limit, industry=args.industry
            )

    clusters = group_products_into_clusters(products, cluster_by_category=args.cluster_by_category)
    unit = {
        "unit": {
            "id": args.unit_id,
            "kind": "classify",
            "manufacturer": args.manufacturer or "multi",
            "shortlist_source": source_used,
        },
        "instructions": (
            "Read .agents/skills/etim-classify/references/scope-guidance.md. "
            "Choose ONLY a served class_id per cluster or null. Cap bare-SKU confidence at 0.6. "
            "Always give what_it_is: a short plain trade name for the product."
        ),
        "clusters": clusters,
        "response_schema": {
            "type": "object",
            "properties": {
                "decisions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "cluster_id": {"type": "integer"},
                            "class_id": {"type": ["string", "null"]},
                            "confidence": {"type": "number"},
                            "rationale": {"type": "string"},
                            "what_it_is": {"type": "string"},
                        },
                        "required": [
                            "cluster_id",
                            "class_id",
                            "confidence",
                            "rationale",
                            "what_it_is",
                        ],
                    },
                }
            },
            "required": ["decisions"],
        },
    }
    store = RunStore(args.run_dir)
    out_path = store.save_json(args.out_name, unit)
    print(
        json.dumps(
            {
                "unit_path": str(out_path),
                "shortlist_source": source_used,
                "clusters": len(clusters),
                "with_candidates": sum(1 for c in clusters if c.get("candidates")),
            },
            indent=2,
        )
    )
    return 0


def run_extract_pages_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Concurrently fetch and extract structured product evidence + PDF excerpts."
    )
    p.add_argument("--urls-file", type=Path, required=True)
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--out-name", default="extracted.json")
    p.add_argument("--concurrency", type=int, default=6)
    p.add_argument(
        "--fetch-pdf", action="store_true", help="Also fetch primary PDF & extract excerpt"
    )
    p.add_argument("--pdf-excerpt-chars", type=int, default=700)
    p.add_argument("--proxy", default=None, help="Optional proxy URL or host:port:user:pass")
    p.add_argument("--playwright-fallback", action="store_true")
    p.add_argument("--max-playwright", type=int, default=25)
    p.add_argument("--domain-memory", type=Path, default=None)
    p.add_argument("--no-domain-memory", action="store_true")
    p.add_argument("--reprobe", action="store_true")
    return asyncio.run(_run_extract_pages(p.parse_args(argv)))


def run_shortlist_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Build an ETIM classify unit from extracted products or local taxonomy cache."
    )
    p.add_argument("--extracted-file", type=Path, default=None)
    p.add_argument(
        "--pass1-unit", type=Path, default=None, help="Pass-1 unit JSON for hint re-retrieval"
    )
    p.add_argument(
        "--hint-proposal", type=Path, default=None, help="Pass-1 proposal with what_it_is hints"
    )
    p.add_argument("--run-dir", type=Path, required=True)
    p.add_argument("--out-name", default="units/classify-unit.json")
    p.add_argument("--fetched-only", action="store_true", help="Skip unfetched rows")
    p.add_argument(
        "--candidates-file", type=Path, default=None, help="Optional pre-fetched candidate map"
    )
    p.add_argument("--taxonomy-file", type=Path, default=None, help="Cached ETIM taxonomy JSON")
    p.add_argument("--sql-helper", type=Path, default=None, help="Read-only SQL helper script")
    p.add_argument("--refresh-taxonomy", action="store_true")
    p.add_argument("--use-catalog-api", action="store_true")
    p.add_argument("--candidate-limit", type=int, default=25)
    p.add_argument("--cluster-by-category", action="store_true")
    p.add_argument("--industry", default="electrical")
    p.add_argument("--manufacturer", default=None)
    p.add_argument("--unit-id", type=int, default=1)
    p.add_argument("--base-url", default=None)
    return asyncio.run(_run_shortlist(p.parse_args(argv)))


def split_classify_unit(unit: dict[str, Any], size: int) -> list[dict[str, Any]]:
    """Split a classify unit into chunks with cluster ids renumbered 1..k.

    Each chunk is a self-contained task for a cheap harness subagent; `_id_map` restores
    the real ids on merge (models miscount sparse ids like 28-37).
    """
    clusters = list(unit.get("clusters") or [])
    chunks = []
    for start in range(0, len(clusters), size):
        part = clusters[start : start + size]
        chunks.append(
            {
                **unit,
                "clusters": [{**c, "cluster_id": i} for i, c in enumerate(part, 1)],
                "_id_map": {str(i): int(c["cluster_id"]) for i, c in enumerate(part, 1)},
            }
        )
    return chunks


def merge_chunk_proposals(
    unit: dict[str, Any], chunks: list[dict[str, Any]], proposals: list[dict[str, Any]]
) -> tuple[dict[str, Any], ValidationResult]:
    """Map chunk decisions back to real ids, clean codes, abstain on invalid picks."""
    decisions: list[dict[str, Any]] = []
    for chunk, prop in zip(chunks, proposals, strict=True):
        normalize_class_ids(prop)
        id_map = chunk["_id_map"]
        for d in prop.get("decisions") or []:
            real = id_map.get(str(d.get("cluster_id"))) if isinstance(d, dict) else None
            if real is not None:
                decisions.append({**d, "cluster_id": real})
    merged = salvage_etim_classify(unit, {"decisions": decisions})
    return merged, validate_etim_classify(unit, merged)


def run_chunks_cli(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Split a classify unit for cheap subagents, or merge their proposals."
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("split")
    sp.add_argument("--unit-file", type=Path, required=True)
    sp.add_argument("--out-dir", type=Path, required=True)
    sp.add_argument("--size", type=int, default=10)
    mp = sub.add_parser("merge")
    mp.add_argument("--unit-file", type=Path, required=True)
    mp.add_argument("--out-dir", type=Path, required=True, help="Dir holding chunk-N files")
    mp.add_argument("--out", type=Path, required=True, help="Merged proposal path")
    args = p.parse_args(argv)
    unit = json.loads(args.unit_file.read_text(encoding="utf-8"))

    if args.cmd == "split":
        args.out_dir.mkdir(parents=True, exist_ok=True)
        chunks = split_classify_unit(unit, args.size)
        paths = []
        for i, chunk in enumerate(chunks, 1):
            path = args.out_dir / f"chunk-{i}.json"
            path.write_text(json.dumps(chunk, ensure_ascii=False), encoding="utf-8")
            paths.append(
                {"chunk": str(path), "proposal": str(args.out_dir / f"chunk-{i}-proposal.json")}
            )
        print(json.dumps({"chunks": paths}, indent=2))
        return 0

    chunk_paths = sorted(
        args.out_dir.glob("chunk-*[0-9].json"), key=lambda q: int(q.stem.split("-")[1])
    )
    chunks = [json.loads(q.read_text(encoding="utf-8")) for q in chunk_paths]
    proposals = []
    missing = []
    for q in chunk_paths:
        prop_path = q.with_name(f"{q.stem}-proposal.json")
        if prop_path.is_file():
            proposals.append(json.loads(prop_path.read_text(encoding="utf-8")))
        else:
            missing.append(prop_path.name)
            proposals.append({"decisions": []})
    merged, validation = merge_chunk_proposals(unit, chunks, proposals)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    low = [
        d["cluster_id"]
        for d in merged["decisions"]
        if d.get("class_id") and float(d.get("confidence") or 0) < 0.85
    ]
    print(
        json.dumps(
            {
                "merged": str(args.out),
                "decisions": len(merged["decisions"]),
                "missing_proposals": missing,
                "valid": validation.ok,
                "errors": validation.errors[:5],
                "review_low_confidence_cluster_ids": low,
            },
            indent=2,
        )
    )
    return 0 if validation.ok and not missing else 2
