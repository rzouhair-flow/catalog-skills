#!/usr/bin/env bash
[ -n "${BASH_VERSION:-}" ] || exec bash "$0" "$@"
set -eu
cd "$(dirname "$0")/.."
has() { command -v "$1" >/dev/null; }
os=$(uname -s)
disk=$(df -Pk . | awk 'END {print int($4/1048576)}')
if [[ $os == Darwin ]]; then
  if bytes=$(sysctl -n hw.memsize 2>/dev/null); then ram=$(( bytes / 1048576 ))
  else ram=$(system_profiler SPHardwareDataType | awk '/Memory: .* GB/ {print $2*1024; exit}'); fi
  ram=${ram:-0}
  key=security
else
  ram=$(awk '/^MemTotal:/ {print int($2/1024)}' /proc/meminfo)
  key=secret-tool
fi
slots=$(( (ram - 4096) / 1332 ))
(( slots <= 6 )) || slots=6
(( slots >= 0 )) || slots=0
python_ok() { "$1" -c 'import sys; sys.exit(sys.version_info < (3,12))' 2>/dev/null; }
python_ready() {
  python_ok .venv/bin/python || python_ok python3 || python_ok python3.12 ||
    { has uv && uv python find --offline --no-python-downloads '>=3.12' >/dev/null 2>&1; }
}
engine() { .venv/bin/python -c 'import catalog_skills, httpx, mcp, bs4' 2>/dev/null; }
browser() { .venv/bin/python -c 'import playwright.sync_api' 2>/dev/null; }
chromium() {
  .venv/bin/python - 2>/dev/null <<'PY'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    import os
    raise SystemExit(not os.access(p.chromium.executable_path, os.X_OK))
PY
}
[[ ${BASH_SOURCE[0]} == "$0" ]] || return 0
case ${1:-} in ''|--dry-run) ;; *) echo "Usage: setup/install.sh [--dry-run]" >&2; exit 2;; esac
mode=${1:-}
package() {
  if has brew; then brew install "$1"
  elif has apt-get; then sudo apt-get install "${2:-$1}"
  else echo "Use your system package manager for $1"; return 1; fi
}
check() {
  local name=$1 fix=$2 reply
  shift 2
  if "$@"; then printf '%-24s ok\n' "$name"; return; fi
  printf '%-24s missing   %s\n' "$name" "$fix"
  [[ $mode != --dry-run && $fix != Manual* ]] || return 0
  read -r -p "Run this fix? [y/N] " reply || return 0
  case "$reply" in
    y|Y|yes|YES) if eval "$fix" && "$@"; then echo "Fixed $name"; else echo "Recheck $name after setup"; fi;;
  esac
}
printf '%-24s %-9s %s\n' Tool State 'How to fix (package uses Homebrew or apt)'
check git 'package git' has git
if has brew; then fix='brew install uv'; else fix='pipx install uv'; fi
if ! has brew && ! has pipx; then check pipx 'package pipx' has pipx; fi
check uv "$fix" has uv
check 'Python 3.12+' 'uv python install 3.12' python_ready
check node 'package node nodejs' has node
check npx 'package node npm' has npx
check 'Catalog engine' 'uv sync --extra browser' engine
check Playwright 'uv sync --extra browser' browser
check Chromium '.venv/bin/playwright install chromium' chromium
check jq 'package jq' has jq
check curl 'package curl' has curl
if [[ $key == security ]]; then check security 'Manual: restore macOS system tools' has security
else check secret-tool 'package libsecret libsecret-tools' has secret-tool; fi
check 'codex (optional)' 'npm install -g @openai/codex' has codex
check 'claude (optional)' 'npm install -g @anthropic-ai/claude-code' has claude
for cli in agy hc; do check "$cli (optional)" "Manual: get approved $cli installer from team lead" has "$cli"; done
check 'gh (optional)' 'package gh' has gh
check "Disk $disk GiB free" 'Manual: free at least 10 GiB' test "$disk" -ge 10
check "RAM $ram MiB" 'Manual: use a machine with 4 GiB or more' test "$ram" -ge 4096
echo "Browser ceiling: $slots. Viewing saved files needs no installs."
