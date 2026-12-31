"""Safe async Catalog HTTP client with dry-run guard and automatic lease release."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any
from urllib.parse import quote, urlsplit

import httpx

from .rate_limit import RateLimit


def _validate_base_url(base_url: str) -> str:
    parsed = urlsplit(base_url.strip())
    loopback = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
        raise ValueError("CATALOG_BASE_URL must use HTTPS or a loopback HTTP URL")
    if not parsed.hostname:
        raise ValueError("CATALOG_BASE_URL is missing a hostname")
    return base_url.rstrip("/")


class CatalogClient:
    """Thin async HTTP wrapper over Catalog's catalog and ETIM work APIs."""

    def __init__(
        self,
        base_url: str | None = None,
        token: str | None = None,
        *,
        dry_run: bool = False,
        timeout: float = 120.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        resolved_url = base_url or os.environ.get("CATALOG_BASE_URL", "")
        if not resolved_url:
            raise ValueError("Set CATALOG_BASE_URL or pass --base-url")
        self.base_url = _validate_base_url(resolved_url)
        parsed = urlsplit(self.base_url)
        loopback = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
        self.token = token if token is not None else os.environ.get("CATALOG_ACCESS_TOKEN")
        if not self.token and not loopback and transport is None:
            raise ValueError("Set CATALOG_ACCESS_TOKEN for non-loopback Catalog API access")
        self.dry_run = dry_run
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        self._rate = RateLimit()
        self._client = httpx.AsyncClient(
            limits=httpx.Limits(max_connections=None),
            base_url=self.base_url,
            headers=headers,
            timeout=timeout,
            follow_redirects=False,
            transport=transport,
        )

    async def __aenter__(self) -> CatalogClient:
        return self

    async def __aexit__(self, *_exc: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        await self._rate.wait(self.base_url)
        resp = await self._client.request(method, path, **kwargs)
        self._rate.observe(self.base_url, resp)
        if resp.status_code == 422:
            detail: Any
            try:
                detail = resp.json()
            except ValueError:
                detail = resp.text
            raise CatalogValidationError(resp.status_code, detail)
        resp.raise_for_status()
        if not resp.content:
            return {}
        return resp.json()

    # ── ETIM work queue (/example/taxonomy/tasks/*) ───────────────────────

    async def claim_etim_unit(self, worker: str, kind: str | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {"worker": worker}
        if kind:
            params["kind"] = kind
        return await self._request("GET", "/example/taxonomy/tasks/next", params=params)

    async def submit_etim_unit(
        self, unit_id: int, worker: str, result: dict[str, Any]
    ) -> dict[str, Any]:
        if self.dry_run:
            return {"dry_run": True, "skipped_post": f"/example/taxonomy/tasks/{unit_id}/submit"}
        return await self._request(
            "POST",
            f"/example/taxonomy/tasks/{unit_id}/submit",
            json={"worker": worker, "result": result},
        )

    async def release_etim_unit(
        self, unit_id: int, worker: str, reason: str | None = None
    ) -> dict[str, Any]:
        body: dict[str, Any] = {"worker": worker}
        if reason:
            body["reason"] = reason
        return await self._request("POST", f"/example/taxonomy/tasks/{unit_id}/release", json=body)

    async def etim_work_status(self) -> dict[str, Any]:
        return await self._request("GET", "/example/taxonomy/tasks/status")

    async def start_etim_apply(self, manufacturer_id: int | None = None) -> dict[str, Any]:
        body: dict[str, Any] = {"mode": "etim_apply"}
        if manufacturer_id is not None:
            body["manufacturer_id"] = manufacturer_id
        if self.dry_run:
            return {"dry_run": True, "skipped_post": "/example/taxonomy/jobs", "body": body}
        return await self._request("POST", "/example/taxonomy/jobs", json=body)

    # ── Catalog work queue (/example/inventory/tasks/*) ─────────────────

    async def claim_catalog_work(self, worker: str, kind: str | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {"worker": worker}
        if kind:
            params["kind"] = kind
        return await self._request("GET", "/example/inventory/tasks/next", params=params)

    async def submit_catalog_work(
        self, item_id: int, worker: str, result: dict[str, Any]
    ) -> dict[str, Any]:
        if self.dry_run:
            return {"dry_run": True, "skipped_post": f"/example/inventory/tasks/{item_id}/result"}
        return await self._request(
            "POST",
            f"/example/inventory/tasks/{item_id}/result",
            json={"worker": worker, "result": result},
        )

    async def release_catalog_work(self, item_id: int, worker: str) -> dict[str, Any]:
        return await self._request(
            "POST",
            f"/example/inventory/tasks/{item_id}/release",
            json={"worker": worker},
        )

    # ── Catalog pipeline, config, scrapes, and runs ─────────────────

    async def get_pipeline(
        self,
        *,
        blocked_only: bool = True,
        industry: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"blocked_only": str(blocked_only).lower()}
        if industry:
            params["industry"] = industry
        if limit is not None:
            params["limit"] = limit
        return await self._request("GET", "/example/inventory/stages", params=params)

    async def list_runs(self, *, status: str | None = None, limit: int = 100) -> dict[str, Any]:
        params: dict[str, Any] = {"limit": limit}
        if status:
            params["status"] = status
        return await self._request("GET", "/example/inventory/jobs", params=params)

    async def get_run(self, run_id: int) -> dict[str, Any]:
        return await self._request("GET", f"/example/inventory/jobs/{run_id}")

    async def wait_run(
        self, run_id: int, *, seconds: int = 25, max_polls: int = 60
    ) -> dict[str, Any]:
        for _ in range(max_polls):
            progress = await self._request(
                "GET", f"/example/inventory/jobs/{run_id}/wait", params={"seconds": seconds}
            )
            if progress.get("finished"):
                return await self.get_run(run_id)
        raise TimeoutError(f"Run {run_id} did not finish after {max_polls} wait polls")

    async def get_run_sample(self, run_id: int) -> dict[str, Any]:
        return await self._request("GET", f"/example/inventory/jobs/{run_id}/sample")

    async def put_manufacturer_config(self, slug: str, payload: dict[str, Any]) -> dict[str, Any]:
        path = f"/example/inventory/makers/{quote(slug, safe='')}/config"
        if self.dry_run:
            return {"dry_run": True, "skipped_put": path}
        return await self._request("PUT", path, json=payload)

    async def start_scrape(self, slug: str, mode: str = "pilot") -> dict[str, Any]:
        path = f"/example/inventory/makers/{quote(slug, safe='')}/scrape"
        if self.dry_run:
            return {"dry_run": True, "skipped_post": path, "body": {"mode": mode}}
        return await self._request("POST", path, json={"mode": mode})

    async def start_gather(
        self,
        slug: str,
        *,
        mode: str = "full",
        stages: list[str] | None = None,
        force: bool = False,
    ) -> dict[str, Any]:
        path = f"/example/inventory/makers/{quote(slug, safe='')}/gather"
        body: dict[str, Any] = {"mode": mode, "force": force}
        if stages is not None:
            body["stages"] = stages
        if self.dry_run:
            return {"dry_run": True, "skipped_post": path, "body": body}
        return await self._request("POST", path, json=body)

    @asynccontextmanager
    async def etim_lease(
        self, unit_id: int, worker: str, *, release_reason: str = "aborted"
    ) -> AsyncIterator[dict[str, bool]]:
        """Ensure an ETIM lease is released if not explicitly marked submitted."""
        state = {"submitted": False}
        try:
            yield state
        finally:
            if not state["submitted"]:
                await self.release_etim_unit(unit_id, worker, reason=release_reason)

    @asynccontextmanager
    async def catalog_lease(self, item_id: int, worker: str) -> AsyncIterator[dict[str, bool]]:
        """Ensure a catalog work lease is released if not explicitly marked submitted."""
        state = {"submitted": False}
        try:
            yield state
        finally:
            if not state["submitted"]:
                await self.release_catalog_work(item_id, worker)


class CatalogValidationError(Exception):
    """Raised on HTTP 422 so callers can run 1 bounded corrective retry."""

    def __init__(self, status_code: int, detail: Any) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Catalog HTTP {status_code}: {detail}")
