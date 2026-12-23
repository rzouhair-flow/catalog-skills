# Run `sh setup/install.sh --dry-run` to see what this computer is missing (1 min)

Each tool, what it does, and who needs it. Mac uses Homebrew (`brew`), Linux uses `apt`. Unsure? [Install with your assistant](INSTALL-WITH-AGENT.md).

## Who needs what

| Role | Needs |
|---|---|
| View results | Nothing. Open the data pack. |
| Check sites, scrape | Core tools + browser |
| ETIM classification | Core tools + one assistant CLI |
| Prepare a send | Core tools + your own service token |

## Core tools (everyone who runs tasks)

| Tool | What it does | Mac | Linux |
|---|---|---|---|
| git | Gets and updates this folder | `brew install git` | `sudo apt-get install git` |
| uv | Installs Python and the Python packages | `brew install uv` | `pipx install uv` |
| Python 3.12+ | Runs the engine | `uv python install 3.12` | same |
| Python packages | Engine libraries, pinned in `pyproject.toml` + `uv.lock` | `uv sync` | same |
| node + npx | Runs the browser helper (Playwright MCP) | `brew install node` | `sudo apt-get install nodejs npm` |
| jq, curl | Read and fetch data in scripts | `brew install jq curl` | `sudo apt-get install jq curl` |

## Browser (checking sites, scraping)

| Tool | What it does | Install |
|---|---|---|
| Playwright | Drives a browser from scripts | `uv sync --extra browser` |
| Chromium | The browser it drives | `.venv/bin/playwright install chromium` |

## Assistant and helpers (optional)

| Tool | What it does | Install |
|---|---|---|
| claude | Claude Code assistant | `npm install -g @anthropic-ai/claude-code` |
| codex | Codex assistant | `npm install -g @openai/codex` |
| gh | GitHub from the terminal | `brew install gh` / `sudo apt-get install gh` |
| Keychain tool | Stores tokens safely: `security` (Mac, built in), `secret-tool` (Linux) | Linux: `sudo apt-get install libsecret-tools` |
| Other assistant CLIs, terminal managers | Only if your team uses them | Ask your team lead |

## Machine

1. Disk: at least 10 GB free (`df -h .`).
2. Memory: no minimum. More memory lets more browsers run smoothly. Details: [PARALLEL.md](PARALLEL.md).
3. Check all of it at once: `sh setup/doctor.sh`.
