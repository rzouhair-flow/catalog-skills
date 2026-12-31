"""One isolated Playwright MCP server per direct or fixed-proxy worker."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

OBSCURA_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
)
BASELINE_UA = "Obscura CatalogSkills/1.0"


def binary():
    local = Path(sys.executable).with_name("obscura")
    return str(local) if os.access(local, os.X_OK) else shutil.which("obscura")


@contextmanager
def serve(proxy=None, stderr=None, *, user_agent=OBSCURA_UA):
    args = [binary(), "serve", "--host", "127.0.0.1", "--port", "0"]
    args.extend(["--user-agent", user_agent])
    if proxy:
        if urlsplit(proxy).username is not None:
            raise ValueError("Use a credential-free local proxy relay for Obscura")
        args.extend(["--proxy", proxy])
    with tempfile.TemporaryDirectory() as tmp:
        ready = Path(tmp) / "ready"
        with subprocess.Popen(
            [*args, "--ready-file", ready],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=stderr,
        ) as server:
            try:
                for _ in range(100):
                    if server.poll() is not None:
                        raise RuntimeError("Obscura exited during startup")
                    if ready.exists():
                        port = json.loads(ready.read_text())["port"]
                        yield f"ws://127.0.0.1:{port}"
                        return
                    time.sleep(0.05)
                raise TimeoutError("Obscura startup timed out")
            finally:
                server.terminate()


def main():
    from playwright.sync_api import sync_playwright

    proxy = os.getenv("CATALOG_HTTP_PROXY")
    if proxy and urlsplit(proxy).username is not None:
        sys.exit("Use a credential-free local proxy relay for MCP")
    cmd = ["npx", "-y", "@playwright/mcp@0.0.88"]
    engine = os.getenv("CATALOG_BROWSER", "auto")
    if engine == "obscura" or (engine == "auto" and binary()):
        if not binary():
            sys.exit("Run bash setup/install-obscura.sh")
        with serve(proxy) as endpoint:
            return subprocess.call([*cmd, "--cdp-endpoint", endpoint])
    with sync_playwright() as pw:
        if engine == "auto":
            engine = "visible"
        if engine not in ("webkit", "chromium", "visible"):
            sys.exit("Expected auto, obscura, webkit, chromium or visible")
        if engine == "webkit":
            cmd.extend(["--browser", "webkit"])
        else:
            cmd.extend(["--executable-path", pw.chromium.executable_path])
    if engine != "visible":
        cmd.append("--headless")
    if proxy:
        cmd.extend(["--proxy-server", proxy])
    os.execvp(cmd[0], [*cmd, "--isolated"])


class VisiblePage:
    """Use the pinned visible MCP server for navigation and rendered DOM reads."""

    def __init__(self, session, tab):
        self.session = session
        self.tab = tab

    async def call(self, script):
        code = f"async root => {{ const page = root.context().pages()[{self.tab}]; {script} }}"
        reply = await self.session.call_tool("browser_run_code_unsafe", {"code": code})
        if reply.isError or not reply.content:
            raise RuntimeError("Visible Playwright MCP failed")
        result = reply.content[0].text.removeprefix("### Result\n")
        return json.JSONDecoder().raw_decode(result)[0]

    async def goto(self, url, **kwargs):
        from types import SimpleNamespace

        data = await self.call(
            f"let r; try {{ r = await page.goto({json.dumps(url)}, "
            f"{{waitUntil:'domcontentloaded',timeout:{int(kwargs.get('timeout', 5000))}}});"
            "} catch(e) { if (e.name === 'TimeoutError') return {timedOut:true}; throw e; }"
            """const h = r.headers();
            return {url:page.url(), status:r.status(), headers:Object.fromEntries(
            ['content-type','content-disposition','retry-after','cf-mitigated']
            .filter(k=>k in h).map(k=>[k,h[k]]))};"""
        )
        if data.get("timedOut"):
            raise TimeoutError
        self.url = data["url"]
        return SimpleNamespace(**data)

    async def read(self, expression):
        # Stay below MCP's inline output limit. Store a single snapshot across chunks.
        snapshot = await self.call(
            f"page.catalogSnapshot = {expression};"
            "return {size:page.catalogSnapshot.length,url:page.url()};"
        )
        self.url = snapshot["url"]
        size = snapshot["size"]
        if not 0 <= size <= 20_000_000:
            raise ValueError("Oversized MCP snapshot")
        chunks = []
        for start in range(0, size, 8000):
            part = await self.call(
                f"return {{text:page.catalogSnapshot.slice({start},{start + 8000})}};"
            )
            chunks.append(part["text"])
        return "".join(chunks).encode("utf-16", "surrogatepass").decode("utf-16")

    async def content(self):
        return await self.read("await page.content()")

    async def body_text(self):
        return await self.read("await page.locator('body').innerText({timeout:5000})")


async def visible_worker(index, tabs, proxy, worker):
    import asyncio

    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    config = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).resolve())],
        env={
            "CATALOG_BROWSER": "visible",
            "CATALOG_HTTP_PROXY": proxy or "",
            **{
                k: os.environ[k]
                for k in (
                    "DISPLAY",
                    "WAYLAND_DISPLAY",
                    "XAUTHORITY",
                    "XDG_RUNTIME_DIR",
                    "HOME",
                    "PATH",
                )
                if k in os.environ
            },
        },
    )
    async with stdio_client(config) as (rd, wr), ClientSession(rd, wr) as session:
        await session.initialize()
        pages = [VisiblePage(session, i) for i in range(tabs)]
        await pages[0].call(
            f"await Promise.all(Array.from({{length:{tabs}-root.context().pages().length}},"
            "()=>root.context().newPage())); return true;"
        )
        async with asyncio.TaskGroup() as tasks:
            for page in pages:
                tasks.create_task(worker(index, page))


if __name__ == "__main__":
    sys.exit(main())
