"""Dual-backend headless Playwright HTML fetcher (zero LangGraph).

Automatically selects the right backend for the current runtime environment:
- `server` mode: `DirectPlaywrightFetcher` (`playwright.async_api`, blocks heavy
  image/font/media requests, no Node/`npx` subprocess).
- `harness` mode: `PlaywrightMcpFetcher` (`npx @playwright/mcp`).
"""

from __future__ import annotations

import asyncio
import contextlib
import importlib
import json
import os
import re
import shutil
from contextlib import AsyncExitStack
from datetime import timedelta
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from .runtime_env import RuntimeProfile, detect_runtime

MCP_PACKAGE = "@playwright/mcp@0.0.86"
_HTML_EVAL = (
    "async () => JSON.stringify({url: location.href, title: document.title, "
    "html: (document.documentElement?.outerHTML || '').slice(0, 1500000)})"
)
_SERVER_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
_BLOCKED_RESOURCE_TYPES = frozenset({"image", "media", "font"})


def normalize_proxy_url(raw: str | None) -> str | None:
    """Normalize `host:port:user:pass` or standard proxy URL into an HTTP proxy URL."""
    text = (raw or "").strip()
    if not text:
        return None
    if "://" in text:
        parsed = urlsplit(text)
        if parsed.scheme not in {"http", "https", "socks5", "socks5h"} or not parsed.hostname:
            raise ValueError("Unsupported proxy URL scheme or missing host")
        return text
    parts = text.split(":")
    if len(parts) == 4:
        host, port, user, password = parts
        if not host or not port.isdigit():
            raise ValueError("Proxy host:port:user:pass must have valid host and numeric port")
        return f"http://{user}:{password}@{host}:{port}"
    if len(parts) == 2 and parts[0] and parts[1].isdigit():
        return f"http://{parts[0]}:{parts[1]}"
    raise ValueError("Proxy must be a URL or host:port[:user:pass]")


def redact_proxy_url(raw: str | None) -> str | None:
    """Redact credentials from a proxy URL before logging or saving to disk."""
    if not raw:
        return None
    try:
        norm = normalize_proxy_url(raw)
    except ValueError:
        return "<invalid-proxy>"
    if not norm:
        return None
    parsed = urlsplit(norm)
    port = f":{parsed.port}" if parsed.port else ""
    if parsed.username or parsed.password:
        return f"{parsed.scheme}://***:***@{parsed.hostname}{port}"
    return f"{parsed.scheme}://{parsed.hostname}{port}"


def _playwright_proxy_dict(proxy_url: str | None) -> dict[str, str] | None:
    """Convert a normalized proxy URL into Playwright's `{server, username, password}` dict."""
    if not proxy_url:
        return None
    parsed = urlsplit(proxy_url)
    port = f":{parsed.port}" if parsed.port else ""
    cfg: dict[str, str] = {"server": f"{parsed.scheme}://{parsed.hostname}{port}"}
    if parsed.username:
        cfg["username"] = unquote(parsed.username)
    if parsed.password:
        cfg["password"] = unquote(parsed.password)
    return cfg


def _extract_mcp_json(result: Any) -> dict[str, Any]:
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", None)
        if not isinstance(text, str):
            continue
        cleaned = text.removeprefix("### Result\n").split("\n### ", 1)[0].strip()
        for cand in (cleaned,):
            try:
                parsed = json.loads(cand)
                if isinstance(parsed, str):
                    parsed = json.loads(parsed)
                if isinstance(parsed, dict) and "html" in parsed:
                    return parsed
            except ValueError:
                pass
        match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(1))
                if isinstance(parsed, dict) and "html" in parsed:
                    return parsed
            except ValueError:
                continue
    return {}


def mcp_launch_args(
    *, browser: str = "chrome", headed: bool = False, user_data_dir: Path | None = None
) -> list[str]:
    args = ["-y", MCP_PACKAGE]
    if not headed:
        args.append("--headless")
    args += ["--user-data-dir", str(user_data_dir)] if user_data_dir else ["--isolated"]
    return [
        *args,
        "--browser",
        browser,
        "--timeout-navigation",
        "15000",
        "--timeout-action",
        "5000",
    ]


class PlaywrightMcpFetcher:
    """Harness-mode Playwright MCP fetcher (`npx @playwright/mcp`)."""

    backend_name = "playwright_mcp"

    def __init__(
        self,
        *,
        proxy: str | None = None,
        browser: str = "chrome",
        timeout_seconds: float = 15.0,
        headed: bool = False,
        user_data_dir: Path | None = None,
        challenge_wait_seconds: float = 0.0,
    ) -> None:
        self.proxy = normalize_proxy_url(proxy)
        self.browser = browser
        self.timeout_seconds = timeout_seconds
        # Headed + persistent profile: a real local Chrome passes most Cloudflare checks,
        # a human can click a captcha, and `cf_clearance` survives to the next run.
        self.headed = headed
        self.user_data_dir = user_data_dir
        self.challenge_wait_seconds = challenge_wait_seconds
        self._stack = AsyncExitStack()
        self._session: ClientSession | None = None

    async def __aenter__(self) -> PlaywrightMcpFetcher:
        npx = shutil.which("npx")
        if not npx:
            raise RuntimeError("npx is required for Playwright MCP backend")
        args = mcp_launch_args(
            browser=self.browser, headed=self.headed, user_data_dir=self.user_data_dir
        )
        env = dict(os.environ)
        if self.proxy:
            env["PLAYWRIGHT_MCP_PROXY_SERVER"] = self.proxy
        params = StdioServerParameters(command=npx, args=args, env=env)
        read_stream, write_stream = await self._stack.enter_async_context(stdio_client(params))
        self._session = await self._stack.enter_async_context(
            ClientSession(
                read_stream,
                write_stream,
                read_timeout_seconds=timedelta(seconds=self.timeout_seconds),
            )
        )
        await self._session.initialize()
        return self

    async def __aexit__(self, *_exc: object) -> None:
        if self._session is not None:
            with contextlib.suppress(Exception):
                await asyncio.wait_for(self._session.call_tool("browser_close", {}), timeout=5.0)
        await self._stack.aclose()
        self._session = None

    async def fetch_html(self, url: str, *, wait_seconds: float = 0.0) -> tuple[str, str]:
        """Navigate to `url` and return `(final_url, rendered_html)`."""
        if self._session is None:
            raise RuntimeError("PlaywrightMcpFetcher must be entered with 'async with'")
        nav = await asyncio.wait_for(
            self._session.call_tool("browser_navigate", {"url": url}),
            timeout=self.timeout_seconds,
        )
        if getattr(nav, "isError", False):
            raise RuntimeError(f"Playwright navigation error for {url}")
        if wait_seconds > 0:
            await asyncio.sleep(wait_seconds)
        final_url, html = await self._read_page(url)
        if self.challenge_wait_seconds > 0:
            from .domain_memory import is_cloudflare_or_waf_html

            deadline = asyncio.get_running_loop().time() + self.challenge_wait_seconds
            while is_cloudflare_or_waf_html(html) and asyncio.get_running_loop().time() < deadline:
                await asyncio.sleep(2.0)
                final_url, html = await self._read_page(url)
        return final_url, html

    async def _read_page(self, url: str) -> tuple[str, str]:
        assert self._session is not None
        evaluated = await asyncio.wait_for(
            self._session.call_tool("browser_evaluate", {"function": _HTML_EVAL}),
            timeout=min(15.0, self.timeout_seconds),
        )
        if getattr(evaluated, "isError", False):
            raise RuntimeError(f"Playwright evaluate error for {url}")
        data = _extract_mcp_json(evaluated)
        return str(data.get("url") or url), str(data.get("html") or "")


class DirectPlaywrightFetcher:
    """Server-mode direct Python `playwright.async_api` fetcher (no Node/MCP subprocess)."""

    backend_name = "python_playwright"

    def __init__(
        self,
        *,
        proxy: str | None = None,
        timeout_seconds: float = 15.0,
        block_heavy_assets: bool = True,
    ) -> None:
        self.proxy = normalize_proxy_url(proxy)
        self.timeout_seconds = timeout_seconds
        self.block_heavy_assets = block_heavy_assets
        self._pw_cm: Any = None
        self._pw: Any = None
        self._browser: Any = None
        self._context: Any = None

    async def __aenter__(self) -> DirectPlaywrightFetcher:
        try:
            pw_mod = importlib.import_module("playwright.async_api")
        except ImportError as exc:
            raise RuntimeError(
                "playwright Python package is not installed; install `playwright` "
                "or switch backend to `playwright_mcp`"
            ) from exc
        self._pw_cm = pw_mod.async_playwright()
        self._pw = await self._pw_cm.__aenter__()
        launch_kwargs: dict[str, Any] = {"headless": True}
        proxy_cfg = _playwright_proxy_dict(self.proxy)
        if proxy_cfg:
            launch_kwargs["proxy"] = proxy_cfg
        self._browser = await self._pw.chromium.launch(**launch_kwargs)
        self._context = await self._browser.new_context(user_agent=_SERVER_USER_AGENT)
        if self.block_heavy_assets:
            async def _route_filter(route: Any) -> None:
                if route.request.resource_type in _BLOCKED_RESOURCE_TYPES:
                    await route.abort()
                else:
                    await route.continue_()

            await self._context.route("**/*", _route_filter)
        return self

    async def __aexit__(self, *_exc: object) -> None:
        if self._context is not None:
            with contextlib.suppress(Exception):
                await asyncio.wait_for(self._context.close(), timeout=5.0)
        if self._browser is not None:
            with contextlib.suppress(Exception):
                await asyncio.wait_for(self._browser.close(), timeout=5.0)
        if self._pw_cm is not None:
            with contextlib.suppress(Exception):
                await asyncio.wait_for(self._pw_cm.__aexit__(None, None, None), timeout=5.0)
        self._context = None
        self._browser = None
        self._pw = None
        self._pw_cm = None

    async def fetch_html(self, url: str, *, wait_seconds: float = 0.0) -> tuple[str, str]:
        """Navigate a fresh page to `url` and return `(final_url, rendered_html)`."""
        if self._context is None:
            raise RuntimeError("DirectPlaywrightFetcher must be entered with 'async with'")
        page = await self._context.new_page()
        try:
            async def navigate(timeout: float):
                return await asyncio.wait_for(
                    page.goto(url, wait_until="domcontentloaded", timeout=int(timeout * 1000)),
                    timeout=timeout + 1.0,
                )

            try:
                response = await navigate(min(5.0, self.timeout_seconds))
            except Exception as exc:
                if type(exc).__name__ != "TimeoutError" or self.timeout_seconds <= 5:
                    raise
                response = await navigate(self.timeout_seconds)
            if response is not None and (response.status == 429 or "retry-after" in response.headers):
                raise RuntimeError("Browser rate limit or Retry-After")
            if wait_seconds > 0:
                await asyncio.sleep(wait_seconds)
            html = await asyncio.wait_for(page.content(), timeout=min(15.0, self.timeout_seconds))
            return str(page.url or url), str(html or "")[:1_500_000]
        finally:
            with contextlib.suppress(Exception):
                await asyncio.wait_for(page.close(), timeout=3.0)


class PlaywrightHtmlFetcher:
    """Environment-aware Playwright fetcher dispatching to Python Playwright or Playwright MCP."""

    def __init__(
        self,
        *,
        proxy: str | None = None,
        browser: str = "chrome",
        timeout_seconds: float = 15.0,
        backend: str = "auto",
        runtime: RuntimeProfile | None = None,
    ) -> None:
        self.proxy = normalize_proxy_url(proxy)
        self.browser = browser
        self.timeout_seconds = timeout_seconds
        self.runtime = runtime or detect_runtime(
            browser_backend=None if backend == "auto" else backend
        )
        self.active_backend = (
            self.runtime.browser_backend if backend == "auto" else backend
        )
        self._impl: DirectPlaywrightFetcher | PlaywrightMcpFetcher | None = None

    async def __aenter__(self) -> PlaywrightHtmlFetcher:
        if self.active_backend == "python_playwright":
            self._impl = DirectPlaywrightFetcher(
                proxy=self.proxy, timeout_seconds=self.timeout_seconds
            )
        elif self.active_backend == "playwright_mcp":
            self._impl = PlaywrightMcpFetcher(
                proxy=self.proxy,
                browser=self.browser,
                timeout_seconds=self.timeout_seconds,
            )
        else:
            raise RuntimeError(
                f"No Playwright backend available (mode={self.runtime.mode}, "
                f"backend={self.active_backend})"
            )
        await self._impl.__aenter__()
        return self

    async def __aexit__(self, *_exc: object) -> None:
        if self._impl is not None:
            await self._impl.__aexit__(*_exc)
            self._impl = None

    @property
    def _session(self) -> Any:
        """Expose underlying MCP session when running in `playwright_mcp` mode."""
        return getattr(self._impl, "_session", None)

    async def fetch_html(self, url: str, *, wait_seconds: float = 0.0) -> tuple[str, str]:
        if self._impl is None:
            raise RuntimeError("PlaywrightHtmlFetcher must be entered with 'async with'")
        return await self._impl.fetch_html(url, wait_seconds=wait_seconds)


def fallback_browser(
    profile_root: Path | None = None, *, use_proxy: bool = False,
) -> PlaywrightHtmlFetcher | PlaywrightMcpFetcher:
    """Browser for pages a site refuses to plain HTTP. In a harness: a visible Chrome with a
    separate browser profile (the scraper's headed fallback). Elsewhere, or with
    CATALOG_HEADED_FALLBACK=0: the default headless fetcher.
    Profile dir: CATALOG_BROWSER_PROFILE. Ladder rung 3 only (use_proxy=True or
    CATALOG_BROWSER_PROXY=1): the user's proxy (resolve_proxy) routes that visible browser."""
    runtime = detect_runtime()
    if (runtime.mode == "harness" and shutil.which("npx")
            and os.environ.get("CATALOG_HEADED_FALLBACK", "1") != "0"):
        profile = os.environ.get("CATALOG_BROWSER_PROFILE") or str(
            (profile_root or Path.cwd() / "runs" / "_cache") / "browser-profile")
        # parallel jobs: Chromium locks a profile to one browser; the next one gets its own
        if os.path.lexists(Path(profile) / "SingletonLock"):
            profile = f"{profile}-{os.getpid()}"
        from .domain_memory import resolve_proxy  # lazy: domain_memory imports this module
        return PlaywrightMcpFetcher(headed=True, user_data_dir=Path(profile),
                                    proxy=resolve_proxy()[0] if use_proxy or os.environ.get(
                                        "CATALOG_BROWSER_PROXY") == "1" else None,
                                    challenge_wait_seconds=0.0, timeout_seconds=15.0)
    return PlaywrightHtmlFetcher(runtime=runtime)
