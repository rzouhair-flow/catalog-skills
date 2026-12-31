"""Shared per-host Retry-After deadlines within one asynchronous job."""
import asyncio
import time
from email.utils import parsedate_to_datetime
from typing import Any
from urllib.parse import urlsplit

import httpx


def retry_after(value: str | None) -> float:
    if value:
        if value.isdecimal():
            return float(value)
        try:
            return max(0.0, parsedate_to_datetime(value).timestamp() - time.time())
        except (TypeError, ValueError, OverflowError, OSError):
            pass
    return 1.0


class RateLimit:
    def __init__(self) -> None:
        self.deadlines: dict[str, float] = {}

    async def wait(self, url: str) -> None:
        host = urlsplit(url).hostname or ""
        while (delay := self.deadlines.get(host, 0) - time.monotonic()) > 0:
            await asyncio.sleep(delay)

    async def get(self, client: httpx.AsyncClient, url: str, **kwargs: Any) -> httpx.Response:
        await self.wait(url)
        try:
            response = await client.get(url, **kwargs)
        except httpx.TimeoutException:
            # A timeout is the only reason to relax the initial timeout.
            if "timeout" in kwargs or client.timeout.read is None:
                raise
            await self.wait(url)
            response = await client.get(url, timeout=client.timeout.read * 2, **kwargs)
        self.observe(url, response)
        return response

    def observe(self, url: str, response: httpx.Response) -> None:
        header = response.headers.get("Retry-After")
        if response.status_code == 429 or header:
            deadline = time.monotonic() + retry_after(header)
            for host in (urlsplit(url).hostname, response.url.host):
                if host:
                    self.deadlines[host] = max(self.deadlines.get(host, 0), deadline)
