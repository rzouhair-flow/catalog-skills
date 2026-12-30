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


def binary():
    local = Path(sys.executable).with_name("obscura")
    return str(local) if os.access(local, os.X_OK) else shutil.which("obscura")


@contextmanager
def serve(proxy=None):
    args = [binary(), "serve", "--host", "127.0.0.1", "--port", "0"]
    if proxy:
        if urlsplit(proxy).username is not None:
            raise ValueError("Use a credential-free local proxy relay for Obscura")
        args.extend(["--proxy", proxy])
    with tempfile.TemporaryDirectory() as tmp:
        ready = Path(tmp) / "ready"
        with subprocess.Popen(
            [*args, "--ready-file", ready], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL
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


if __name__ == "__main__":
    sys.exit(main())
