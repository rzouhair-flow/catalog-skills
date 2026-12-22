#!/usr/bin/env bash
[ -n "${BASH_VERSION:-}" ] || exec bash "$0" "$@"
set -eu
source "$(dirname "$0")/install.sh"
file=setup/answers.local.yaml
[[ -r $file ]] || { echo 'Run setup/questionnaire.sh first'; exit 1; }
get() { sed -n "s/^$1: //p" "$file"; }
role=$(get role)
limit=$(get parallel_browsers)
[[ $limit =~ ^[0-6]$ ]] || { echo "Invalid answers. Repeat setup/questionnaire.sh"; exit 1; }
echo "Viewing local files is available. Selected role $role. Results $(get results)."
[[ $limit -le $slots ]] || limit=$slots
echo "RAM $ram MiB, free disk $disk GiB, browser limit $limit, proxies $(get proxy_count)."
models=''
for cli in codex claude agy; do
  if [[ $(get "$cli") == yes ]]; then
    if has "$cli"; then models="$models $cli"; else echo "$cli unavailable"; fi
  fi
done
echo "Available assistants:${models:- none}"
if [[ $role == view ]]; then echo "Ready to view local files."; exit 0; fi
stop() { echo "Blocked. $1"; exit 1; }
(( disk >= 10 && ram >= 4096 )) || stop 'Need 10 GiB free and 4 GiB RAM.'
has uv && python_ready && engine || stop 'Run setup/install.sh for uv and the Python engine.'
case $role in
  scrape)
    has jq && has curl && has node && has npx && browser && chromium && (( limit > 0 )) ||
      stop 'Check browser allowance, jq, curl, Node and Chromium with setup/install.sh.'
    if [[ $(get proxies) == yes && -z ${CATALOG_HTTP_PROXY:-} ]]; then stop 'Load your approved proxy from the keychain.'; fi
    echo 'Local scrape tools present. Check site permission, worth and capacity first.';;
  etim)
    echo 'Local ETIM tools present.'
    [[ -n $models ]] || stop 'Model runs need a selected CLI. Local classification remains available.'
    echo 'Check sign-in and quota before model runs.';;
  send)
    [[ $(get catalog_access) == yes && -n ${CATALOG_ACCESS_TOKEN:-} && -n ${CATALOG_BASE_URL:-} ]] ||
      stop 'Check access and load your catalog API environment.'
    echo 'Send configuration present. Access unverified. Separate approval required.';;
  *) stop 'Repeat setup/questionnaire.sh';;
esac
