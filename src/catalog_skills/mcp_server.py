"""Zero-LangGraph MCP server for the catalog skills agent (stdio + Streamable HTTP).

Installable in any MCP-capable harness (Claude Code, Claude Desktop / Cowork, Codex,
Cursor, Antigravity) locally over `stdio` or remotely over `streamable-http`.
"""

from __future__ import annotations

import argparse
import asyncio
import hmac
import ipaddress
import json
import os
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import Field

from .catalog_ops import fetch_and_extract_pages, plan_free_gather, probe_free_platform
from .client import CatalogClient
from .domain_memory import (
    DEFAULT_DOMAIN_MEMORY_PATH,
    DomainMemory,
    normalize_domain,
    resolve_proxy,
)
from .etim_taxonomy import EtimTaxonomyIndex, default_taxonomy_cache, load_or_sync_taxonomy
from .playwright_fetch import redact_proxy_url
from .registry import default_skills_dir, discover_skills, load_skill_body
from .runtime_env import RuntimeProfile, detect_runtime
from .validators import (
    ValidationResult,
    validate_catalog_audit,
    validate_etim_classify,
    validate_etim_mapping,
    validate_etim_sheet,
    validate_recon_config,
)

_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_USER_CACHE_DIR = Path.home() / ".cache" / "catalog-skills-mcp"


def _default_writable_cache_path(repo_default: Path, env_var: str, filename: str) -> Path:
    """Use env override, the repo default (`_shared/`) when in a checkout, else `~/.cache/...`."""
    override = (os.environ.get(env_var) or "").strip()
    if override:
        return Path(override).expanduser()
    repo_root = Path(__file__).resolve().parents[2]
    if (repo_root / ".agents" / "skills").is_dir():
        return repo_default
    return _USER_CACHE_DIR / filename


def _validate_public_http_url(url_or_domain: str, *, allow_private: bool = False) -> str:
    """Ensure a URL uses public HTTP(S) without embedded credentials or SSRF hosts."""
    raw = (url_or_domain or "").strip()
    if not raw:
        raise ValueError("URL or domain cannot be empty")
    normalized = raw if "://" in raw else f"https://{raw}"
    parsed = urlsplit(normalized)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported URL scheme {parsed.scheme!r}; use http or https")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Credentials in URL are not allowed")
    host = (parsed.hostname or "").strip().lower()
    if not host:
        raise ValueError("URL is missing a hostname")
    if not allow_private:
        if host in _LOOPBACK_HOSTS or host.endswith(".local") or host.endswith(".internal"):
            raise ValueError(f"Private or loopback host {host!r} is blocked")
        try:
            ip = ipaddress.ip_address(host)
        except ValueError:
            ip = None
        if ip is not None and (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            raise ValueError(f"Non-public IP address {host!r} is blocked")
    return normalized


def _parse_allowed_hosts(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


def _build_transport_security(
    host: str, allowed_hosts: list[str] | None = None
) -> TransportSecuritySettings | None:
    explicit = [h for h in (allowed_hosts or []) if h]
    if explicit:
        return TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=explicit,
        )
    if host in _LOOPBACK_HOSTS:
        # Let FastMCP apply its built-in loopback host allowlist.
        return None
    # Non-loopback container bind behind reverse proxy (e.g. Render) without explicit host list.
    return TransportSecuritySettings(enable_dns_rebinding_protection=False)


def _validate_etim_proposal(unit: dict[str, Any], proposal: dict[str, Any]) -> ValidationResult:
    kind = str((unit.get("unit") or {}).get("kind") or unit.get("kind") or "classify").lower()
    if kind == "mapping":
        return validate_etim_mapping(unit, proposal)
    if kind == "sheets":
        return validate_etim_sheet(unit, proposal)
    return validate_etim_classify(unit, proposal)


class _BearerAuthAndHealthApp:
    """Minimal ASGI wrapper adding `/health` and optional Bearer auth to FastMCP HTTP."""

    def __init__(
        self,
        inner_app: Callable[[dict[str, Any], Any, Any], Awaitable[None]],
        *,
        api_key: str | None,
        health_payload: dict[str, Any],
    ) -> None:
        self._inner = inner_app
        self._api_key = (api_key or "").strip() or None
        self._health_bytes = json.dumps(health_payload).encode("utf-8")

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope.get("type") != "http":
            await self._inner(scope, receive, send)
            return

        path = scope.get("path") or ""
        method = (scope.get("method") or "GET").upper()
        if path == "/health" and method == "GET":
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(self._health_bytes)).encode("ascii")),
                ],
            })
            await send({"type": "http.response.body", "body": self._health_bytes})
            return

        if self._api_key is not None:
            headers = {
                k.decode("latin-1").lower(): v.decode("latin-1")
                for k, v in (scope.get("headers") or [])
            }
            auth = headers.get("authorization", "")
            prefix = "Bearer "
            supplied = auth[len(prefix) :].strip() if auth.startswith(prefix) else ""
            if not hmac.compare_digest(supplied, self._api_key):
                body = json.dumps({"error": "unauthorized"}).encode("utf-8")
                await send({
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [
                        (b"content-type", b"application/json"),
                        (b"www-authenticate", b"Bearer"),
                        (b"content-length", str(len(body)).encode("ascii")),
                    ],
                })
                await send({"type": "http.response.body", "body": body})
                return

        await self._inner(scope, receive, send)


def create_skills_mcp_server(
    *,
    runtime: RuntimeProfile | None = None,
    runtime_mode: str | None = None,
    browser_backend: str | None = None,
    skills_dir: Path | None = None,
    domain_memory_path: Path | None = None,
    taxonomy_cache_path: Path | None = None,
    taxonomy_index: EtimTaxonomyIndex | None = None,
    proxy: str | None = None,
    catalog_base_url: str | None = None,
    catalog_token: str | None = None,
    dry_run: bool = False,
    allow_private_urls: bool | None = None,
    host: str = "127.0.0.1",
    port: int = 8000,
    streamable_http_path: str = "/mcp",
    allowed_hosts: list[str] | None = None,
    catalog_transport: httpx.AsyncBaseTransport | None = None,
    page_http_client: httpx.AsyncClient | None = None,
) -> FastMCP:
    """Create the zero-LangGraph `catalog-skills` FastMCP server."""
    active_runtime = runtime or detect_runtime(
        override_mode=runtime_mode,
        browser_backend=browser_backend,
    )
    resolved_skills_dir = (skills_dir or default_skills_dir()).resolve()
    resolved_memory_path = domain_memory_path or _default_writable_cache_path(
        DEFAULT_DOMAIN_MEMORY_PATH, "CATALOG_DOMAIN_MEMORY_PATH", "domain-profiles.json"
    )
    resolved_taxonomy_path = taxonomy_cache_path or _default_writable_cache_path(
        default_taxonomy_cache(), "CATALOG_ETIM_TAXONOMY_PATH", "etim-taxonomy.json"
    )
    raw_private = os.environ.get("CATALOG_MCP_ALLOW_PRIVATE_URLS", "").strip().lower()
    allow_private = (
        raw_private in {"1", "true", "yes"}
        if allow_private_urls is None
        else allow_private_urls
    )
    resolved_proxy, proxy_source = resolve_proxy(proxy)
    cached_taxonomy: list[EtimTaxonomyIndex | None] = [taxonomy_index]

    server = FastMCP(
        "catalog-skills",
        instructions=(
            "Zero-LangGraph manufacturer catalog scraping, recon, audit, and ETIM toolkit. "
            "Call `list_skills` / `get_skill_instructions` (or read `skill://{name}`) for "
            "workflow playbooks. Use `probe_domain` and `fetch_and_extract` for free-first "
            "extraction with persistent domain memory, `etim_shortlist` for candidate recall, "
            "and `etim_*` / `catalog_*` tools for validated Catalog queue operations."
        ),
        host=host,
        port=port,
        streamable_http_path=streamable_http_path,
        stateless_http=True,
        json_response=True,
        transport_security=_build_transport_security(host, allowed_hosts),
    )

    def _make_client(*, call_dry_run: bool = False) -> CatalogClient:
        return CatalogClient(
            base_url=catalog_base_url,
            token=catalog_token,
            dry_run=dry_run or call_dry_run,
            transport=catalog_transport,
        )

    def _load_memory() -> DomainMemory:
        return DomainMemory(resolved_memory_path)

    async def _get_taxonomy() -> EtimTaxonomyIndex:
        if cached_taxonomy[0] is not None:
            return cached_taxonomy[0]
        base_url = catalog_base_url or os.environ.get("CATALOG_BASE_URL")
        rows = await load_or_sync_taxonomy(
            resolved_taxonomy_path,
            base_url=base_url,
        )
        idx = EtimTaxonomyIndex(rows)
        cached_taxonomy[0] = idx
        return idx

    # ── MCP Resources & Prompt (skill playbooks for every harness) ──

    @server.resource("skill://index")
    def skill_index_resource() -> str:
        """JSON index of available catalog skills (frontmatter only)."""
        skills = discover_skills(resolved_skills_dir)
        payload = [
            {"name": meta.name, "description": meta.description}
            for meta in skills.values()
        ]
        return json.dumps(payload, indent=2)

    @server.resource("skill://{skill_name}")
    def skill_body_resource(skill_name: str) -> str:
        """Full Markdown playbook (`SKILL.md`) for one catalog skill."""
        return load_skill_body(skill_name, resolved_skills_dir)

    @server.prompt()
    def skill_playbook(skill_name: str) -> str:
        """Load a catalog skill's full playbook as an agent prompt."""
        body = load_skill_body(skill_name, resolved_skills_dir)
        return (
            f"Follow the `{skill_name}` playbook below using the `catalog-skills` MCP tools. "
            f"Validate every proposal locally before submitting.\n\n{body}"
        )

    # ── Local discovery, extraction, and taxonomy tools ─────────────

    @server.tool()
    def runtime_info() -> dict[str, Any]:
        """Inspect detected `server` vs `harness` runtime, browser backend, proxy, and skills."""
        skills = discover_skills(resolved_skills_dir)
        return {
            "runtime": active_runtime.to_dict(),
            "proxy_configured": bool(resolved_proxy),
            "proxy_source": proxy_source,
            "proxy_redacted": redact_proxy_url(resolved_proxy) if resolved_proxy else None,
            "catalog_configured": bool(
                catalog_base_url or os.environ.get("CATALOG_BASE_URL")
            ),
            "dry_run": dry_run,
            "domain_memory_path": str(resolved_memory_path),
            "skills_dir": str(resolved_skills_dir),
            "skills": sorted(skills.keys()),
        }

    @server.tool()
    def list_skills() -> list[dict[str, str]]:
        """List available catalog skills with short descriptions (progressive disclosure)."""
        skills = discover_skills(resolved_skills_dir)
        return [
            {"name": meta.name, "description": meta.description}
            for meta in skills.values()
        ]

    @server.tool()
    def get_skill_instructions(
        skill_name: Annotated[
            str, Field(description="Skill name, e.g. 'etim-classify' or 'catalog-recon'")
        ],
    ) -> dict[str, str]:
        """Load the full Markdown instructions (`SKILL.md`) for one skill on demand."""
        body = load_skill_body(skill_name, resolved_skills_dir)
        return {"name": skill_name, "instructions": body}

    @server.tool()
    async def probe_domain(
        url_or_domain: Annotated[
            str, Field(description="Public manufacturer domain or URL, e.g. 'satco.com'")
        ],
    ) -> dict[str, Any]:
        """Zero-token platform probe (robots.txt, sitemaps, Shopify/WooCommerce JSON, WAF)."""
        safe_url = _validate_public_http_url(url_or_domain, allow_private=allow_private)
        return await probe_free_platform(
            safe_url,
            client=page_http_client,
            proxy=resolved_proxy,
        )

    @server.tool()
    async def fetch_and_extract(
        urls: Annotated[
            list[str],
            Field(min_length=1, max_length=25, description="1 to 25 public product URLs"),
        ],
        fetch_primary_pdf: bool = False,
        playwright_fallback: bool = True,
        reprobe_domains: bool = False,
        concurrency: Annotated[int | None, Field(ge=1)] = None,
    ) -> dict[str, Any]:
        """Fetch product pages with HTTP-first -> API/proxy/Playwright -> PDF/HTML extraction."""
        safe_urls = [_validate_public_http_url(u, allow_private=allow_private) for u in urls]
        memory = _load_memory()
        pages = await fetch_and_extract_pages(
            safe_urls,
            concurrency=concurrency,
            fetch_primary_pdf=fetch_primary_pdf,
            proxy=resolved_proxy,
            playwright_fallback=playwright_fallback,
            domain_memory=memory,
            reprobe_domains=reprobe_domains,
            runtime=active_runtime,
            client=page_http_client,
        )
        memory.save()
        return {
            "count": len(pages),
            "runtime_mode": active_runtime.mode,
            "browser_backend": active_runtime.browser_backend,
            "pages": pages,
        }

    @server.tool()
    def domain_memory_lookup(
        domain: Annotated[
            str | None, Field(description="Optional domain or URL to filter (omit for all)")
        ] = None,
    ) -> dict[str, Any]:
        """Read learned per-domain transport, grain, API, and WAF profiles."""
        memory = _load_memory()
        if domain:
            key = normalize_domain(domain)
            return {"domain": key, "profile": memory.get(key)}
        profiles = memory.all_profiles()
        return {"count": len(profiles), "domains": profiles}

    @server.tool()
    async def etim_shortlist(
        product_name: Annotated[str, Field(min_length=1, max_length=500)],
        description: str = "",
        category: str = "",
        subcategory: str = "",
        industry: str | None = "electrical",
        limit: Annotated[int, Field(ge=1, le=50)] = 25,
    ) -> dict[str, Any]:
        """Rank ETIM class candidates lexically from local/synced taxonomy cache (0 LLM tokens)."""
        taxonomy = await _get_taxonomy()
        product = {
            "product_name": product_name,
            "description": description,
            "category": category,
            "subcategory": subcategory,
        }
        candidates = taxonomy.rank(product, limit=limit, industry=industry)
        return {"count": len(candidates), "industry": industry, "candidates": candidates}

    # ── Catalog ETIM queue tools ────────────────────────────────

    @server.tool()
    async def etim_claim_unit(
        worker: Annotated[str, Field(min_length=1, max_length=80)] = "etim-mcp-1",
        kind: Literal["classify", "mapping", "sheets"] | None = None,
    ) -> dict[str, Any]:
        """Claim the next open ETIM work unit from Catalog."""
        async with _make_client() as client:
            return await client.claim_etim_unit(worker=worker, kind=kind)

    @server.tool()
    async def etim_validate_and_submit(
        unit: Annotated[dict[str, Any], Field(description="Full unit JSON from etim_claim_unit")],
        proposal: Annotated[dict[str, Any], Field(description="Structured ETIM decision payload")],
        worker: Annotated[str, Field(min_length=1, max_length=80)] = "etim-mcp-1",
        dry_run_only: bool = False,
    ) -> dict[str, Any]:
        """Validate an ETIM proposal locally first, then submit to Catalog if valid."""
        validation = _validate_etim_proposal(unit, proposal)
        if not validation.ok:
            return {
                "submitted": False,
                "validation": validation.to_dict(),
            }
        unit_id = int((unit.get("unit") or {}).get("id") or unit.get("id") or 0)
        if unit_id <= 0:
            raise ValueError("unit is missing a positive integer id")
        async with _make_client(call_dry_run=dry_run_only) as client:
            response = await client.submit_etim_unit(unit_id, worker, proposal)
        return {
            "submitted": not (dry_run or dry_run_only),
            "validation": validation.to_dict(),
            "response": response,
        }

    @server.tool()
    async def etim_release_unit(
        unit_id: Annotated[int, Field(ge=1)],
        worker: Annotated[str, Field(min_length=1, max_length=80)] = "etim-mcp-1",
        reason: str | None = "released_by_mcp",
    ) -> dict[str, Any]:
        """Release a claimed ETIM work lease back to Catalog."""
        async with _make_client() as client:
            return await client.release_etim_unit(unit_id, worker, reason=reason)

    # ── Catalog queue tools ─────────────────────────────

    @server.tool()
    async def catalog_work_claim(
        worker: Annotated[
            str,
            Field(
                min_length=1,
                max_length=80,
                description="Use 'audit-...' for audit work and 'recon-...' for recon work",
            ),
        ] = "audit-mcp-1",
        kind: Literal["audit", "recon"] | None = None,
        fetch_audit_pages: bool = True,
    ) -> dict[str, Any]:
        """Claim a catalog work item; auto-fetches live evidence for audit items."""
        async with _make_client() as client:
            job = await client.claim_catalog_work(worker=worker, kind=kind)
        item = job.get("item")
        if not item or not fetch_audit_pages or item.get("kind") != "audit":
            return job
        sample = (item.get("payload") or {}).get("sample") or []
        urls = [str(s["url"]) for s in sample if isinstance(s, dict) and s.get("url")]
        if not urls:
            return job
        safe_urls = [_validate_public_http_url(u, allow_private=allow_private) for u in urls]
        memory = _load_memory()
        pages = await fetch_and_extract_pages(
            safe_urls,
            fetch_primary_pdf=False,
            proxy=resolved_proxy,
            playwright_fallback=True,
            domain_memory=memory,
            runtime=active_runtime,
            client=page_http_client,
        )
        memory.save()
        by_url = {str(p.get("requested_url") or p.get("url")): p for p in pages}
        enriched = [
            {**entry, "live_evidence": by_url.get(str(entry.get("url") or ""), {"fetched": False})}
            for entry in sample
            if isinstance(entry, dict)
        ]
        return {
            **job,
            "item": {
                **item,
                "payload": {**(item.get("payload") or {}), "sample": enriched},
            },
        }

    @server.tool()
    async def catalog_work_validate_and_submit(
        job: Annotated[dict[str, Any], Field(description="Job JSON from catalog_work_claim")],
        proposal: Annotated[
            dict[str, Any], Field(description="Audit observations or recon result payload")
        ],
        worker: Annotated[str, Field(min_length=1, max_length=80)] = "audit-mcp-1",
        dry_run_only: bool = False,
    ) -> dict[str, Any]:
        """Validate an audit or recon result locally first, then submit to Catalog."""
        item = job.get("item") or {}
        item_kind = str(item.get("kind") or "audit").lower()
        item_id = int(item.get("id") or 0)
        if item_id <= 0:
            raise ValueError("job.item is missing a positive integer id")
        if item_kind == "audit":
            if not worker.startswith("audit-"):
                raise ValueError("Audit worker name must start with 'audit-'")
            validation = validate_catalog_audit(job, proposal)
        elif item_kind == "recon":
            if not worker.startswith("recon-"):
                raise ValueError("Recon worker name must start with 'recon-'")
            config_yaml = str(proposal.get("config_yaml") or "")
            validation = (
                validate_recon_config(config_yaml)
                if config_yaml
                else ValidationResult(ok=True, valid_count=1)
            )
        else:
            validation = ValidationResult(ok=True, valid_count=1)

        if not validation.ok:
            return {"submitted": False, "validation": validation.to_dict()}

        async with _make_client(call_dry_run=dry_run_only) as client:
            response = await client.submit_catalog_work(item_id, worker, proposal)
        return {
            "submitted": not (dry_run or dry_run_only),
            "validation": validation.to_dict(),
            "response": response,
        }

    @server.tool()
    async def catalog_work_release(
        item_id: Annotated[int, Field(ge=1)],
        worker: Annotated[str, Field(min_length=1, max_length=80)] = "audit-mcp-1",
    ) -> dict[str, Any]:
        """Release a claimed catalog work lease."""
        async with _make_client() as client:
            return await client.release_catalog_work(item_id, worker)

    @server.tool()
    async def catalog_gather_plan(
        slugs: list[str] | None = None,
        max_runs: Annotated[int | None, Field(ge=1)] = None,
        execute: bool = False,
    ) -> dict[str, Any]:
        """Plan (or trigger when execute=True) free Catalog gather runs."""
        async with _make_client(call_dry_run=not execute) as client:
            pipeline = await client.get_pipeline(blocked_only=True)
            runs = await client.list_runs(limit=100)
            plan = plan_free_gather(pipeline, runs, slugs=slugs, max_runs=max_runs)
            triggered: list[dict[str, Any]] = []
            if execute and not dry_run:
                async def launch(entry: dict[str, Any]) -> dict[str, Any]:
                    res = await client.start_gather(
                        entry["slug"], mode="full", stages=entry["stages"]
                    )
                    return {"slug": entry["slug"], "response": res}

                triggered = list(await asyncio.gather(*(launch(e) for e in plan["selected"])))
        return {"executed": bool(execute and not dry_run), "plan": plan, "triggered": triggered}

    return server


def build_http_app(
    server: FastMCP,
    *,
    api_key: str | None = None,
    runtime: RuntimeProfile | None = None,
    skills_dir: Path | None = None,
) -> Callable[[dict[str, Any], Any, Any], Awaitable[None]]:
    """Build the Streamable HTTP ASGI app with `/health` and optional Bearer token auth."""
    rt = runtime or detect_runtime()
    skills = sorted(discover_skills(skills_dir).keys())
    return _BearerAuthAndHealthApp(
        server.streamable_http_app(),
        api_key=api_key,
        health_payload={
            "status": "ok",
            "server": "catalog-skills",
            "runtime_mode": rt.mode,
            "browser_backend": rt.browser_backend,
            "skills": skills,
        },
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="catalog-skills-mcp",
        description="Zero-LangGraph MCP server for catalog scraping, recon, audit, and ETIM.",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default=os.environ.get("CATALOG_MCP_TRANSPORT", "stdio"),
        help="MCP transport: 'stdio' for local harness or 'streamable-http' for remote server",
    )
    parser.add_argument(
        "--host",
        default=os.environ.get("CATALOG_MCP_HOST", "127.0.0.1"),
        help="Bind host for streamable-http transport (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT") or os.environ.get("CATALOG_MCP_PORT") or "8000"),
        help="Bind port for streamable-http transport (default: PORT or 8000)",
    )
    parser.add_argument(
        "--mcp-path",
        default=os.environ.get("CATALOG_MCP_PATH", "/mcp"),
        help="HTTP mount path for streamable-http transport (default: /mcp)",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("CATALOG_MCP_API_KEY"),
        help="Optional Bearer token required on streamable-http requests",
    )
    parser.add_argument(
        "--allow-unauthenticated",
        action="store_true",
        help="Explicitly permit non-loopback streamable-http binding without --api-key",
    )
    parser.add_argument(
        "--allowed-hosts",
        default=os.environ.get("CATALOG_MCP_ALLOWED_HOSTS"),
        help="Comma-separated Host headers allowed for DNS rebinding protection",
    )
    parser.add_argument(
        "--runtime-mode",
        choices=["auto", "harness", "server"],
        default=None,
        help="Override auto-detected runtime mode (default: auto)",
    )
    parser.add_argument(
        "--browser-backend",
        choices=["auto", "python_playwright", "playwright_mcp", "none"],
        default="auto",
        help="Override auto-detected Playwright backend",
    )
    parser.add_argument(
        "--proxy",
        default=None,
        help="Optional HTTP proxy override (falls back to CATALOG_HTTP_PROXY / proxy.json)",
    )
    parser.add_argument(
        "--catalog-base-url",
        default=None,
        help="Catalog API base URL (falls back to CATALOG_BASE_URL)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Never submit writes to Catalog; validate locally only",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_arg_parser().parse_args(argv)
    override_mode = None if args.runtime_mode in {None, "auto"} else args.runtime_mode
    runtime = detect_runtime(
        override_mode=override_mode,
        browser_backend=args.browser_backend,
    )
    allowed_hosts = _parse_allowed_hosts(args.allowed_hosts)
    server = create_skills_mcp_server(
        runtime=runtime,
        proxy=args.proxy,
        catalog_base_url=args.catalog_base_url,
        dry_run=args.dry_run,
        host=args.host,
        port=args.port,
        streamable_http_path=args.mcp_path,
        allowed_hosts=allowed_hosts,
    )

    if args.transport == "stdio":
        server.run(transport="stdio")
        return

    if args.host not in _LOOPBACK_HOSTS and not args.api_key and not args.allow_unauthenticated:
        raise SystemExit(
            "Refusing to bind non-loopback streamable-http without --api-key "
            "(or CATALOG_MCP_API_KEY). Pass --allow-unauthenticated only on trusted networks."
        )

    import uvicorn

    app = build_http_app(server, api_key=args.api_key, runtime=runtime)
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
