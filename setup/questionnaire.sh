#!/usr/bin/env bash
[ -n "${BASH_VERSION:-}" ] || exec bash "$0" "$@"
set -eu
source "$(dirname "$0")/install.sh"
case ${1:-} in ''|--defaults) ;; *) echo "Use --defaults or no arguments"; exit 2;; esac
mode=${1:-}
file=setup/answers.local.yaml
if [[ -e $file ]]; then
  if [[ $mode == --defaults ]]; then echo "Keeping existing answers"; exec setup/doctor.sh; fi
  read -r -p "Replace saved answers? [y/N] " reply
  [[ $reply == y || $reply == yes ]] || exit 0
fi
ask() {
  local value
  while true; do
    value=''
    if [[ $mode != --defaults ]]; then read -r -p "$1 [$2] " value; fi
    value=${value:-$2}
    if [[ $value =~ $3 ]]; then printf '%s' "$value"; return; fi
    echo "Invalid entry. Use a listed choice or press Return." >&2
  done
}
role=$(ask 'Choose view, scrape, etim or send' view '^(view|scrape|etim|send)$')
models=''
for cli in codex claude agy; do
  default=no
  if has "$cli"; then default=yes; fi
  answer=$(ask "Can you use $cli? yes/no" "$default" '^(yes|no)$')
  models="$models$cli: $answer
"
done
proxy=$(ask 'Use approved proxies? yes/no' no '^(yes|no)$')
count=0
if [[ $proxy == yes ]]; then count=$(ask 'How many approved proxies?' 1 '^[1-9][0-9]{0,7}$'); fi
routes=$((count + 1))
limit=$(ask "Maximum browsers (0 disables, RAM currently allows $slots)" "$routes" '^(0|[1-9][0-9]{0,8})$')
access=$(ask 'Have catalog API access? yes/no' no '^(yes|no)$')
results=$(ask 'Results folder (letters, numbers, spaces, / . _ -)' deliverables '^[a-zA-Z0-9_./-][a-zA-Z0-9_./ -]*$')
umask 077
tmp=$(mktemp "$file.XXXXXX")
trap 'rm -f "$tmp"' EXIT
cat > "$tmp" <<YAML
role: $role
${models}proxies: $proxy
proxy_count: $count
parallel_browsers: $limit
catalog_access: $access
results: "$results"
YAML
mv "$tmp" "$file"
setup/doctor.sh
