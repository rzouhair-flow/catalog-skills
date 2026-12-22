"""Runtime environment auto-detection (`harness` vs `server`) for dual-mode skills.

Chooses the right browser backend, memory store, proxy policy, and LLM execution mode
automatically without duplicating skill logic:

- `harness` (Claude Code / Codex / AGY / interactive TTY):
  Playwright MCP (`npx @playwright/mcp`), persistent `runs/` artifacts, local domain cache.
- `server` (Render / containers / CI / headless workers):
  Direct Python Playwright (`playwright.async_api`), stateless API LLM runner, ephemeral
  `/tmp` run dirs, and PDF egress kept off per-GB residential proxies.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import sys
import tempfile
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal

RuntimeMode = Literal["harness", "server"]
BrowserBackend = Literal["python_playwright", "playwright_mcp", "none"]

_SERVER_ENV_KEYS = (
    "RENDER",
    "RENDER_SERVICE_ID",
    "FLY_APP_NAME",
    "KUBERNETES_SERVICE_HOST",
    "AWS_EXECUTION_ENV",
    "ECS_CONTAINER_METADATA_URI",
    "RAILWAY_ENVIRONMENT",
    "VERCEL",
    "CI",
)
_HARNESS_ENV_KEYS = (
    "CLAUDECODE",
    "CLAUDE_CODE_ENTRYPOINT",
    "CODEX_SANDBOX",
    "CODEX_THREAD_ID",
    "ANTIGRAVITY_CLI",
    "ANTIGRAVITY_SESSION_ID",
    "AGY_SESSION_ID",
    "CURSOR_AGENT",
    "MCP_SESSION_ID",
)
_SERVER_ENV_VALUES = frozenset({"prod", "production", "staging"})


@dataclass(frozen=True)
class RuntimeProfile:
    mode: RuntimeMode
    detected_by: str
    browser_backend: BrowserBackend
    has_python_playwright: bool
    has_npx: bool
    llm_mode: Literal["harness_session", "stateless_api"]
    memory_backend: Literal["local_file", "catalog_api", "ephemeral_tmp"]
    pdf_use_proxy: bool
    run_dir_root: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _truthy_env(env: Mapping[str, str], key: str) -> bool:
    val = (env.get(key) or "").strip().lower()
    return bool(val) and val not in {"0", "false", "no", "off"}


def detect_runtime(
    *,
    override_mode: str | None = None,
    browser_backend: str | None = None,
    env: Mapping[str, str] | None = None,
    is_tty: bool | None = None,
    has_python_playwright: bool | None = None,
    has_npx: bool | None = None,
) -> RuntimeProfile:
    """Deterministically detect whether execution is in a `server` or agent `harness`."""
    active_env = os.environ if env is None else env
    py_pw = (
        importlib.util.find_spec("playwright") is not None
        if has_python_playwright is None
        else bool(has_python_playwright)
    )
    npx_ok = (shutil.which("npx") is not None) if has_npx is None else bool(has_npx)
    tty = (
        bool(getattr(sys.stdin, "isatty", lambda: False)())
        if is_tty is None
        else bool(is_tty)
    )

    # 1. Explicit override (CLI flag or CATALOG_RUNTIME_MODE) always wins.
    raw_override = (override_mode or active_env.get("CATALOG_RUNTIME_MODE") or "").strip().lower()
    mode: RuntimeMode
    detected_by: str
    if raw_override in {"server", "harness"}:
        mode = "server" if raw_override == "server" else "harness"
        src = "arg" if override_mode else "CATALOG_RUNTIME_MODE"
        detected_by = f"override:{src}"
    elif raw_override:
        raise ValueError(
            f"Unsupported runtime mode {raw_override!r}; expected 'server' or 'harness'"
        )
    else:
        # 2. Server / container environment markers.
        server_hit = next((k for k in _SERVER_ENV_KEYS if _truthy_env(active_env, k)), None)
        env_stage = (active_env.get("ENVIRONMENT") or "").strip().lower()
        harness_hit = next((k for k in _HARNESS_ENV_KEYS if _truthy_env(active_env, k)), None)
        if server_hit:
            mode = "server"
            detected_by = f"server_env:{server_hit}"
        elif env_stage in _SERVER_ENV_VALUES:
            mode = "server"
            detected_by = f"server_env:ENVIRONMENT={env_stage}"
        elif harness_hit:
            mode = "harness"
            detected_by = f"harness_env:{harness_hit}"
        elif tty and npx_ok:
            mode = "harness"
            detected_by = "fallback:interactive_tty_with_npx"
        elif py_pw and not tty:
            mode = "server"
            detected_by = "fallback:headless_python_playwright"
        else:
            mode = "harness" if npx_ok else "server"
            detected_by = "fallback:npx_available" if npx_ok else "fallback:default_server"

    # Resolve browser backend based on explicit preference or runtime mode.
    raw_backend = (
        browser_backend or active_env.get("CATALOG_BROWSER_BACKEND") or "auto"
    ).strip().lower()
    resolved_backend: BrowserBackend
    if raw_backend in {"python_playwright", "playwright_mcp", "none"}:
        resolved_backend = raw_backend  # type: ignore[assignment]
    elif raw_backend != "auto":
        raise ValueError(
            f"Unsupported browser backend {raw_backend!r}; "
            "expected 'auto', 'python_playwright', 'playwright_mcp', or 'none'"
        )
    elif mode == "server":
        if py_pw:
            resolved_backend = "python_playwright"
        elif npx_ok:
            resolved_backend = "playwright_mcp"
        else:
            resolved_backend = "none"
    else:
        if npx_ok:
            resolved_backend = "playwright_mcp"
        elif py_pw:
            resolved_backend = "python_playwright"
        else:
            resolved_backend = "none"

    has_catalog = bool((active_env.get("CATALOG_BASE_URL") or "").strip())
    if mode == "server":
        memory_backend: Literal["local_file", "catalog_api", "ephemeral_tmp"] = (
            "catalog_api" if has_catalog else "ephemeral_tmp"
        )
        run_root = str(Path(tempfile.gettempdir()) / "catalog-skills-runs")
        return RuntimeProfile(
            mode="server",
            detected_by=detected_by,
            browser_backend=resolved_backend,
            has_python_playwright=py_pw,
            has_npx=npx_ok,
            llm_mode="stateless_api",
            memory_backend=memory_backend,
            pdf_use_proxy=False,
            run_dir_root=run_root,
        )

    repo_root = Path(__file__).resolve().parents[2]
    return RuntimeProfile(
        mode="harness",
        detected_by=detected_by,
        browser_backend=resolved_backend,
        has_python_playwright=py_pw,
        has_npx=npx_ok,
        llm_mode="harness_session",
        memory_backend="local_file",
        pdf_use_proxy=True,
        run_dir_root=str(repo_root / "runs"),
    )
