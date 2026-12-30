# Open Terminal in the folder containing README.md (1 min)

Use a Mac or Linux computer with Bash, the program that runs these setup steps. For saved results alone, [open the pack](../docs/USAGE.md#data-packs) without installing anything.

## Preview setup (1 min)

1. Run `sh setup/install.sh --dry-run` to list missing tools without installing them.
2. Run `sh setup/questionnaire.sh --defaults` to create a viewing profile or check your existing answers.
3. Look for `Ready to view local files.` or the result for your existing role.

## Set up a working role (about 15 min)

1. Run `sh setup/install.sh` to see each proposed installation.
2. Type `y` only for tools you need. Press Return to skip a tool.
3. Run `sh setup/questionnaire.sh` to [select your role](questionnaire.md). Answer `y` to replace a saved profile.
4. Fix any `Blocked` message using the [FAQ](../docs/FAQ.md).
5. Run `sh setup/doctor.sh` after changes to check the result.

## Set up Obscura for scraping (about 2 min)

1. Run `bash setup/install-obscura.sh` from the project root after `uv sync --extra browser`, or accept Obscura during setup. The installer checks the [official 0.2.9 archive](https://github.com/h4ckf0r0day/obscura/releases/tag/v0.2.9) against its SHA-256 before installing both binaries in `.venv/bin`. Supports Apple Silicon, Intel Mac and Linux ARM64/x86_64.
2. Verify with `.venv/bin/obscura --version`. Install fallback engines with `.venv/bin/playwright install webkit chromium`. Chromium also supplies the visible reference check.
3. Register this stdio server in your assistant's MCP settings. Replace both paths with absolute paths. Node and npx must be on PATH. First launch fetches [Playwright MCP](https://github.com/microsoft/playwright-mcp) 0.0.88.

   ```json
   {"mcpServers":{"catalog_browser":{"command":"/path/to/catalog-skills/.venv/bin/python","args":["/path/to/catalog-skills/_tools/browser_mcp.py"]}}}
   ```

4. Restart the assistant. Use `browser_navigate` on a permitted sample page and verify a known SKU in the snapshot. Each server starts a separate [Obscura CDP session](https://github.com/h4ckf0r0day/obscura/wiki/Connect-Puppeteer-or-Playwright) on a random loopback port. When Obscura is unavailable, auto selects visible Chromium. For rendering gaps set `CATALOG_BROWSER=visible` for manual review. Stop on access denial.
5. Run `sh setup/doctor.sh`. See [parallel workers](credentials.md#parallel-workers) for routing and limits.

## Start a task (1 min)

1. Open this folder in your approved assistant.
2. Pick a prompt from the [task guide](../docs/USAGE.md).

Use [private setup](credentials.md) only for approved service access.
