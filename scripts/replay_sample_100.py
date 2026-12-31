#!/usr/bin/env python3
"""Blind prepare, 0-token HTTP extraction, and post-run scorer for `sample-100.json`.

Subcommands:
  prepare   Strip all `reference` fields from sample-100.json -> blind-inputs.json.
  extract   Probe seeds + concurrently fetch & extract product pages (+ PDFs) over free HTTP.
  score     Compare extracted.json (+ optional ETIM decisions) against frozen sample-100 references.
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import json
import re
from collections import defaultdict
from html import unescape
from pathlib import Path
from time import perf_counter
from typing import Any
from unicodedata import normalize
from urllib.parse import unquote, urlsplit

from catalog_skills.catalog_ops import fetch_and_extract_pages, probe_free_platform
from catalog_skills.domain_memory import (
    DEFAULT_DOMAIN_MEMORY_PATH,
    DEFAULT_PROXY_CONFIG_PATH,
    DomainMemory,
    clear_proxy_config,
    resolve_proxy,
    save_proxy_config,
)
from catalog_skills.etim_shortlist import run_shortlist_cli
from catalog_skills.etim_taxonomy import EtimTaxonomyIndex, load_or_sync_taxonomy
from catalog_skills.eval_runner import StatelessSkillCaller
from catalog_skills.playwright_fetch import redact_proxy_url
from catalog_skills.registry import load_skill_body
from catalog_skills.runtime_env import detect_runtime
from catalog_skills.skills_worker import decide_etim_classify, enhance_etim_classify
from catalog_skills.store import RunStore

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SAMPLE = (
    REPO_ROOT
    / "catalog-data"
    / "example-http-benchmark"
    / "etim-fresh-100-markdown"
    / "sample-100.json"
)
_SPEC_SKIP_KEYS = frozenset({"_features", "category path", "status"})
_NUM_UNIT_SPACE_RE = re.compile(r"(\d)\s+([a-zA-Z])")


def _norm_text(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(normalize("NFKC", unescape(str(value))).split()).casefold()


def _norm_code(value: Any) -> str:
    return re.sub(r"[\s\-_/]+", "", _norm_text(value))


def _norm_label(value: Any) -> str:
    return " ".join(re.findall(r"\w+", _norm_text(value), flags=re.UNICODE))


_CLOUDINARY_TRANSFORM_RE = re.compile(
    r"(/image/upload/)(?:[a-z]{1,3}_[^/,]+(?:,[a-z]{1,3}_[^/,]+)*/)+",
    re.IGNORECASE,
)


def _norm_url(value: Any) -> tuple[str, str] | None:
    text = str(value or "").strip()
    if not text or "://" not in text:
        return None
    p = urlsplit(text)
    host = (p.hostname or "").lower().removeprefix("www.")
    path = unquote(p.path).rstrip("/").lower() or "/"
    path = _CLOUDINARY_TRANSFORM_RE.sub(r"\1", path)
    return host, path


def _norm_spec_val(value: Any) -> str:
    return _NUM_UNIT_SPACE_RE.sub(r"\1\2", _norm_text(value))


def cmd_prepare(args: argparse.Namespace) -> int:
    sample = json.loads(args.sample_file.read_text(encoding="utf-8"))
    wanted = (
        {s.strip() for s in args.manufacturers.split(",") if s.strip()}
        if args.manufacturers
        else None
    )
    blind_mfrs: list[dict[str, Any]] = []
    total_products = 0
    for mfr in sample.get("manufacturers") or []:
        if wanted and mfr.get("slug") not in wanted:
            continue
        products = list(mfr.get("products") or [])
        if args.max_per_mfr is not None:
            products = products[: args.max_per_mfr]
        blind_products = [
            {
                "rank": p.get("rank"),
                "product_url": p["product_url"],
                "source_product_id": p.get("source_product_id"),
            }
            for p in products
        ]
        total_products += len(blind_products)
        blind_mfrs.append({
            "slug": mfr["slug"],
            "name": mfr["name"],
            "discovery_seed_url": mfr.get("discovery_seed_url"),
            "products": blind_products,
        })

    store = RunStore(args.run_dir)
    out = {
        "benchmark": sample.get("benchmark"),
        "frozen_on": sample.get("frozen_on"),
        "manufacturer_count": len(blind_mfrs),
        "product_count": total_products,
        "manufacturers": blind_mfrs,
    }
    path = store.save_json("blind-inputs.json", out)
    print(
        json.dumps(
            {
                "blind_inputs_path": str(path),
                "manufacturers": [m["slug"] for m in blind_mfrs],
                "product_count": total_products,
            },
            indent=2,
        )
    )
    return 0


async def _run_extract(args: argparse.Namespace) -> int:
    blind = json.loads(args.blind_inputs.read_text(encoding="utf-8"))
    store = RunStore(args.run_dir)
    started = perf_counter()

    seeds: dict[str, str] = {}
    urls: list[str] = []
    meta_by_url: dict[str, dict[str, Any]] = {}
    for mfr in blind.get("manufacturers") or []:
        seed = mfr.get("discovery_seed_url")
        if args.probe and seed:
            seeds[mfr["slug"]] = seed
        for p in mfr.get("products") or []:
            u = str(p["product_url"])
            urls.append(u)
            meta_by_url[u] = {
                "slug": mfr["slug"],
                "manufacturer": mfr["name"],
                "rank": p.get("rank"),
                "source_product_id": p.get("source_product_id"),
            }

    if seeds:
        results = await asyncio.gather(*(
            probe_free_platform(seed, proxy=args.proxy) for seed in seeds.values()
        ))
        store.save_json("probes.json", dict(zip(seeds, results, strict=True)))

    mem = (
        None
        if args.no_domain_memory
        else DomainMemory(args.domain_memory or DEFAULT_DOMAIN_MEMORY_PATH)
    )
    runtime = detect_runtime(
        override_mode=getattr(args, "runtime_mode", None),
        browser_backend=getattr(args, "browser_backend", "auto"),
    )
    extracted = await fetch_and_extract_pages(
        urls,
        concurrency=args.concurrency,
        fetch_primary_pdf=args.fetch_pdf,
        pdf_excerpt_chars=args.pdf_excerpt_chars,
        proxy=args.proxy,
        playwright_fallback=args.playwright_fallback,
        max_playwright_pages=args.max_playwright,
        domain_memory=mem,
        reprobe_domains=args.reprobe,
        runtime=runtime,
    )
    for row in extracted:
        req_url = row.get("requested_url") or row.get("url")
        if req_url in meta_by_url:
            row.update({k: v for k, v in meta_by_url[req_url].items() if k not in row})

    elapsed = round(perf_counter() - started, 2)
    out_path = store.save_json(
        "extracted.json",
        {"elapsed_seconds": elapsed, "count": len(extracted), "products": extracted},
    )
    by_mfr: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    transports: dict[str, int] = defaultdict(int)
    for row in extracted:
        s = str(row.get("slug") or "unknown")
        by_mfr[s]["total"] += 1
        if row.get("fetched"):
            by_mfr[s]["fetched"] += 1
            transports[str(row.get("transport") or "direct_http")] += 1
        if row.get("sku"):
            by_mfr[s]["with_sku"] += 1
        if row.get("specifications"):
            by_mfr[s]["with_specs"] += 1
        if row.get("spec_sheet_url"):
            by_mfr[s]["with_pdf_url"] += 1
        if row.get("pdf_excerpt"):
            by_mfr[s]["with_pdf_text"] += 1

    print(
        json.dumps(
            {
                "extracted_path": str(out_path),
                "elapsed_seconds": elapsed,
                "total": len(extracted),
                "fetched_by_transport": dict(transports),
                "by_manufacturer": {k: dict(v) for k, v in by_mfr.items()},
            },
            indent=2,
        )
    )
    return 0


def _load_etim_map(
    etim_file: Path | None, unit_file: Path | None
) -> dict[str, str | None]:
    if not etim_file or not etim_file.is_file():
        return {}
    raw = json.loads(etim_file.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "decisions" in raw and unit_file and unit_file.is_file():
        unit = json.loads(unit_file.read_text(encoding="utf-8"))
        urls_by_cid = {
            int(c["cluster_id"]): list(c.get("product_urls") or [])
            for c in (unit.get("clusters") or [])
        }
        out: dict[str, str | None] = {}
        for dec in raw.get("decisions") or []:
            cid = int(dec["cluster_id"])
            for u in urls_by_cid.get(cid, []):
                out[str(u)] = dec.get("class_id")
        return out
    if isinstance(raw, dict):
        return {str(k): (str(v) if v is not None else None) for k, v in raw.items()}
    return {}


def cmd_score(args: argparse.Namespace) -> int:
    sample = json.loads(args.sample_file.read_text(encoding="utf-8"))
    ext_data = json.loads(args.extracted_file.read_text(encoding="utf-8"))
    products = ext_data.get("products") if isinstance(ext_data, dict) else ext_data
    ext_by_url = {str(p.get("requested_url") or p.get("url")): p for p in (products or [])}
    etim_by_url = _load_etim_map(args.etim_file, args.unit_file)

    totals: dict[str, int] = defaultdict(int)
    per_mfr: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    row_details: list[dict[str, Any]] = []

    for mfr in sample.get("manufacturers") or []:
        slug = mfr["slug"]
        for entry in mfr.get("products") or []:
            url = str(entry["product_url"])
            if url not in ext_by_url:
                continue
            ref = entry.get("reference") or {}
            got = ext_by_url[url]
            m = per_mfr[slug]
            totals["products"] += 1
            m["products"] += 1
            if got.get("fetched"):
                totals["fetched"] += 1
                m["fetched"] += 1

            # Identifier check (exact SKU vs exploded family variant SKU vs model number)
            ref_sku = _norm_code(ref.get("sku"))
            got_sku = _norm_code(got.get("sku"))
            got_model = _norm_code(got.get("model_number"))
            variant_map = {
                _norm_code(v.get("sku")): v
                for v in (got.get("variants") or [])
                if isinstance(v, dict) and v.get("sku")
            }
            variant_codes = set(variant_map) | {
                _norm_code(s) for s in (got.get("variant_skus") or []) if s
            }
            sku_exact = bool(ref_sku and got_sku and ref_sku == got_sku)
            variant_match = bool(not sku_exact and ref_sku and ref_sku in variant_codes)
            model_match = bool(
                not sku_exact
                and not variant_match
                and ref_sku
                and got_model
                and ref_sku == got_model
            )
            if sku_exact:
                totals["sku_exact"] += 1
                m["sku_exact"] += 1
            elif variant_match:
                totals["variant_match"] += 1
                m["variant_match"] += 1
            elif model_match:
                totals["model_match"] += 1
                m["model_match"] += 1

            # Product name
            if ref.get("product_name"):
                totals["name_base"] += 1
                if _norm_text(ref.get("product_name")) == _norm_text(got.get("product_name")):
                    totals["name_match"] += 1
                    m["name_match"] += 1

            # Image URL
            if ref.get("image_url"):
                totals["img_base"] += 1
                ref_img = _norm_url(ref.get("image_url"))
                raw_imgs = [
                    got.get("image_url"),
                    got.get("og_image"),
                    *(got.get("image_urls") or []),
                ]
                got_imgs = {_norm_url(u) for u in raw_imgs if u}
                if ref_img and ref_img in got_imgs:
                    totals["img_match"] += 1
                    m["img_match"] += 1

            # Spec sheet URL
            if ref.get("spec_sheet_url"):
                totals["pdf_base"] += 1
                ref_pdf = _norm_url(ref.get("spec_sheet_url"))
                extra_links = [
                    item.get("url")
                    for item in (got.get("spec_links") or [])
                    if isinstance(item, dict)
                ]
                got_pdfs = {
                    _norm_url(u)
                    for u in [got.get("spec_sheet_url"), *extra_links]
                    if u
                }
                if ref_pdf and ref_pdf in got_pdfs:
                    totals["pdf_match"] += 1
                    m["pdf_match"] += 1

            # Normalized scalar spec pairs (overlay matched variant row specs when present)
            ref_specs = {
                _norm_label(k): _norm_spec_val(v)
                for k, v in (ref.get("specifications") or {}).items()
                if isinstance(v, (str, int, float, bool))
                and str(k).casefold() not in _SPEC_SKIP_KEYS
                and _norm_label(k)
                and _norm_spec_val(v)
            }
            got_specs = {
                _norm_label(k): _norm_spec_val(v)
                for k, v in (got.get("specifications") or {}).items()
                if isinstance(v, (str, int, float, bool)) and _norm_label(k) and _norm_spec_val(v)
            }
            matched_var = variant_map.get(ref_sku) if ref_sku else None
            if isinstance(matched_var, dict) and isinstance(matched_var.get("specs"), dict):
                for k, v in matched_var["specs"].items():
                    nk, nv = _norm_label(k), _norm_spec_val(v)
                    if nk and nv:
                        got_specs[nk] = nv
            spec_hits = sum(1 for k, v in ref_specs.items() if got_specs.get(k) == v)
            totals["spec_base"] += len(ref_specs)
            totals["spec_match"] += spec_hits
            m["spec_base"] += len(ref_specs)
            m["spec_match"] += spec_hits

            # ETIM agreement
            got_etim = etim_by_url.get(url) or got.get("etim_class_id")
            if ref.get("etim_class_id") and got_etim is not None:
                totals["etim_assigned"] += 1
                m["etim_assigned"] += 1
                if str(ref["etim_class_id"]).upper() == str(got_etim).upper():
                    totals["etim_match"] += 1
                    m["etim_match"] += 1

            row_details.append({
                "slug": slug,
                "url": url,
                "fetched": bool(got.get("fetched")),
                "sku_exact": sku_exact,
                "variant_match": variant_match,
                "model_match": model_match,
                "spec_hits": spec_hits,
                "spec_base": len(ref_specs),
                "etim_ref": ref.get("etim_class_id"),
                "etim_got": got_etim,
            })

    lines = [
        "# Blind Replay Score vs Frozen Reference",
        "",
        "| Manufacturer | Products | Fetched | Exact SKU | Variant | Model "
        "| Spec Pairs | ETIM Match |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for slug in sorted(per_mfr):
        m = per_mfr[slug]
        lines.append(
            f"| `{slug}` | {m['products']} | {m['fetched']}/{m['products']} | "
            f"{m['sku_exact']} | {m['variant_match']} | {m['model_match']} | "
            f"{m['spec_match']}/{m['spec_base']} | "
            f"{m['etim_match']}/{m['etim_assigned']} |"
        )
    id_total = totals["sku_exact"] + totals["variant_match"] + totals["model_match"]
    lines.extend([
        "",
        f"- **Identifiers matched:** {id_total}/{totals['products']} "
        f"({totals['sku_exact']} exact + {totals['variant_match']} exploded variant "
        f"+ {totals['model_match']} model)",
        f"- **Names matched:** {totals['name_match']}/{totals['name_base']}",
        f"- **Images matched:** {totals['img_match']}/{totals['img_base']}",
        f"- **Spec sheet URLs matched:** {totals['pdf_match']}/{totals['pdf_base']}",
        f"- **Scalar spec pairs matched:** {totals['spec_match']}/{totals['spec_base']}",
        f"- **ETIM class agreement:** {totals['etim_match']}/{totals['etim_assigned']}",
    ])
    md = "\n".join(lines) + "\n"
    store = RunStore(args.run_dir)
    score_payload = {
        "totals": dict(totals),
        "per_mfr": {k: dict(v) for k, v in per_mfr.items()},
        "rows": row_details,
    }
    store.save_json("score.json", score_payload)
    report_path = args.run_dir / "score-report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(md, encoding="utf-8")
    print(md)
    return 0



async def _run_etim(args: argparse.Namespace) -> int:
    """Shortlist -> pass-1 -> pass-2 `what_it_is` -> escalation, same path as the worker."""
    shortlist_argv = [
        "--extracted-file", str(args.extracted_file),
        "--run-dir", str(args.run_dir),
        "--out-name", "etim-unit.json",
        "--fetched-only",
    ]
    if args.taxonomy_file:
        shortlist_argv += ["--taxonomy-file", str(args.taxonomy_file)]
    await asyncio.to_thread(run_shortlist_cli, shortlist_argv)
    unit = json.loads((args.run_dir / "etim-unit.json").read_text(encoding="utf-8"))
    index = EtimTaxonomyIndex(await load_or_sync_taxonomy(args.taxonomy_file))
    body = load_skill_body("etim-classify")
    clusters = unit.get("clusters") or []
    chunks = [clusters[i : i + args.chunk_size] for i in range(0, len(clusters), args.chunk_size)]
    started = perf_counter()

    async with contextlib.AsyncExitStack() as stack:
        caller = await stack.enter_async_context(StatelessSkillCaller(model=args.model))
        esc = (
            await stack.enter_async_context(StatelessSkillCaller(model=args.escalate_model))
            if args.escalate_model
            else None
        )
        if args.concurrency is not None and args.concurrency < 1:
            raise ValueError("Concurrency must be positive")
        sem = asyncio.Semaphore(args.concurrency) if args.concurrency else contextlib.nullcontext()

        async def one(chunk: list[dict[str, Any]]) -> dict[str, Any]:
            sub_unit = {**unit, "clusters": chunk}
            async with sem:
                res = await decide_etim_classify(caller, skill_body=body, unit=sub_unit)
                prop, val, p2, n_esc, i_t, o_t, cost = await enhance_etim_classify(
                    sub_unit,
                    res,
                    body,
                    caller=caller,
                    taxonomy_index=index,
                    escalate_caller=esc,
                    escalate_below=args.escalate_below,
                )
            return {
                "decisions": (prop.get("decisions") or []) if val.ok else [],
                "ok": val.ok,
                "errors": val.errors[:3],
                "pass2": p2,
                "escalated": n_esc,
                "in": i_t,
                "out": o_t,
                "cost": cost or 0.0,
            }

        results = await asyncio.gather(*(one(c) for c in chunks))

    decisions = [d for r in results for d in r["decisions"]]
    store = RunStore(args.run_dir)
    store.save_json("etim-decisions.json", {"decisions": decisions})
    summary = {
        "clusters": len(clusters),
        "chunks": len(chunks),
        "chunks_valid": sum(r["ok"] for r in results),
        "chunk_errors": [r["errors"] for r in results if not r["ok"]],
        "decided": sum(1 for d in decisions if d.get("class_id")),
        "pass2_clusters": sum(r["pass2"] for r in results),
        "escalated_clusters": sum(r["escalated"] for r in results),
        "input_tokens": sum(r["in"] for r in results),
        "output_tokens": sum(r["out"] for r in results),
        "cost_usd": round(sum(r["cost"] for r in results), 4),
        "elapsed_s": round(perf_counter() - started, 1),
    }
    store.save_json("etim-summary.json", summary)
    print(json.dumps(summary, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prep = sub.add_parser("prepare", help="Strip reference fields into blind-inputs.json")
    p_prep.add_argument("--sample-file", type=Path, default=DEFAULT_SAMPLE)
    p_prep.add_argument("--run-dir", type=Path, required=True)
    p_prep.add_argument("--manufacturers", default=None, help="Optional comma-separated slugs")
    p_prep.add_argument("--max-per-mfr", type=int, default=None)

    p_ext = sub.add_parser("extract", help="Run 0-token HTTP probe + page/PDF extraction")
    p_ext.add_argument("--blind-inputs", type=Path, required=True)
    p_ext.add_argument("--run-dir", type=Path, required=True)
    p_ext.add_argument("--concurrency", type=int)
    p_ext.add_argument("--fetch-pdf", action="store_true")
    p_ext.add_argument("--pdf-excerpt-chars", type=int, default=700)
    p_ext.add_argument("--probe", action="store_true")
    p_ext.add_argument(
        "--proxy", default=None, help="Proxy URL or host:port:user:pass (or CATALOG_HTTP_PROXY)"
    )
    p_ext.add_argument("--playwright-fallback", action="store_true")
    p_ext.add_argument("--max-playwright", type=int)
    p_ext.add_argument("--domain-memory", type=Path, default=None)
    p_ext.add_argument("--no-domain-memory", action="store_true")
    p_ext.add_argument(
        "--reprobe", action="store_true", help="Ignore cached domain profiles and re-discover"
    )
    p_ext.add_argument("--runtime-mode", default=None, choices=["server", "harness"])
    p_ext.add_argument(
        "--browser-backend",
        default="auto",
        choices=["auto", "python_playwright", "playwright_mcp", "none"],
    )

    p_score = sub.add_parser("score", help="Score extracted outputs against frozen references")
    p_score.add_argument("--sample-file", type=Path, default=DEFAULT_SAMPLE)
    p_score.add_argument("--extracted-file", type=Path, required=True)
    p_score.add_argument("--run-dir", type=Path, required=True)
    p_score.add_argument("--etim-file", type=Path, default=None)
    p_score.add_argument("--unit-file", type=Path, default=None)

    p_etim = sub.add_parser("etim", help="Classify extracted products to ETIM via OpenRouter")
    p_etim.add_argument("--extracted-file", type=Path, required=True)
    p_etim.add_argument("--run-dir", type=Path, required=True)
    p_etim.add_argument("--taxonomy-file", type=Path, default=None)
    p_etim.add_argument("--model", default="google/gemini-2.5-flash-lite")
    p_etim.add_argument("--escalate-model", default="anthropic/claude-sonnet-4.6")
    p_etim.add_argument("--escalate-below", type=float, default=0.85)
    p_etim.add_argument("--chunk-size", type=int, default=10)
    p_etim.add_argument("--concurrency", type=int)

    p_pset = sub.add_parser("proxy-set", help="Save a gitignored local proxy entry (0600)")
    p_pset.add_argument("proxy", help="Proxy URL or host:port:user:pass")
    p_pset.add_argument("--config-path", type=Path, default=DEFAULT_PROXY_CONFIG_PATH)

    p_pstat = sub.add_parser("proxy-status", help="Show active redacted proxy resolution")
    p_pstat.add_argument("--config-path", type=Path, default=DEFAULT_PROXY_CONFIG_PATH)

    p_pclr = sub.add_parser("proxy-clear", help="Remove locally saved proxy entry")
    p_pclr.add_argument("--config-path", type=Path, default=DEFAULT_PROXY_CONFIG_PATH)

    p_dom = sub.add_parser("domains", help="Display learned per-domain transport & JS memory")
    p_dom.add_argument("--domain-memory", type=Path, default=DEFAULT_DOMAIN_MEMORY_PATH)
    p_dom.add_argument("--json", action="store_true", dest="as_json")

    p_rt = sub.add_parser("runtime-info", help="Show detected server vs harness runtime profile")
    p_rt.add_argument("--runtime-mode", default=None, choices=["server", "harness"])
    p_rt.add_argument(
        "--browser-backend",
        default="auto",
        choices=["auto", "python_playwright", "playwright_mcp", "none"],
    )

    args = parser.parse_args(argv)
    if args.cmd == "prepare":
        return cmd_prepare(args)
    if args.cmd == "extract":
        return asyncio.run(_run_extract(args))
    if args.cmd == "etim":
        return asyncio.run(_run_etim(args))
    if args.cmd == "proxy-set":
        print(json.dumps(save_proxy_config(args.proxy, args.config_path), indent=2))
        return 0
    if args.cmd == "proxy-status":
        resolved, src = resolve_proxy(config_path=args.config_path)
        print(
            json.dumps(
                {
                    "configured": bool(resolved),
                    "source": src,
                    "redacted": redact_proxy_url(resolved),
                    "config_path": str(args.config_path),
                },
                indent=2,
            )
        )
        return 0
    if args.cmd == "proxy-clear":
        removed = clear_proxy_config(args.config_path)
        print(json.dumps({"cleared": removed, "config_path": str(args.config_path)}, indent=2))
        return 0
    if args.cmd == "domains":
        mem = DomainMemory(args.domain_memory)
        if args.as_json:
            print(json.dumps(mem.all_profiles(), indent=2))
        else:
            print(mem.format_markdown())
        return 0
    if args.cmd == "runtime-info":
        rt = detect_runtime(
            override_mode=args.runtime_mode, browser_backend=args.browser_backend
        )
        print(json.dumps(rt.to_dict(), indent=2))
        return 0
    return cmd_score(args)


if __name__ == "__main__":
    raise SystemExit(main())
