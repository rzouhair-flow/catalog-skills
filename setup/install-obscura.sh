#!/usr/bin/env bash
set -euo pipefail
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) target=aarch64-macos; hash=4b3dbc9326c935954c6e7f7f119d5e0919b7e9c8647e713f415b87bd036813ca ;;
  Darwin-x86_64) target=x86_64-macos; hash=0d5a69b6a6cdecb3632df354962fe539f51640b8e0b8f79476a9134ceab817ef ;;
  Linux-aarch64|Linux-arm64) target=aarch64-linux; hash=ef709abd0ebe8f1c777c8bf6b143420a9469a4982e3426f3eb626adcf029a527 ;;
  Linux-x86_64) target=x86_64-linux; hash=c96b3997f6a9993b113d3f680d4c0799583dace51bc6329803b34d9ec9c71b25 ;;
  *) echo 'Unsupported Obscura platform. Use WebKit or Chromium.' >&2; exit 1 ;;
esac
dest="$PWD/.venv/bin"
test -d "$dest" || { echo 'Run uv sync --extra browser first.'; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
curl -fsSL "https://github.com/h4ckf0r0day/obscura/releases/download/v0.2.9/obscura-$target.tar.gz" -o archive
if command -v sha256sum >/dev/null; then check=(sha256sum); else check=(shasum -a 256); fi
echo "$hash  archive" | "${check[@]}" -c -
tar -xzf archive obscura obscura-worker
./obscura --version
install -m 755 obscura-worker obscura "$dest/"
