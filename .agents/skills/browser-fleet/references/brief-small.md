# Small-hosts brief (one proxy, a list of small hosts, one after another). PROXY, HOSTS, RUN, JOB come from the prompt.
Progress and result files follow `_shared/rules.md` 5.9 (common format).

You are the lead for every host in your list, alone on your proxy: one browser per host, no splits.
For each host in order: follow `.agents/skills/browser-fleet/references/brief-lead.md` without split mode
(REF = `<RUN>/by-host/<host>.json`; small site: prove the route on REF pages in 05, then capture all).
- After each host write one line to `<RUN>/small-p<PROXY>.txt`:
  `<UTC> <host> rows=<n> found=<n> page_only=<n> not_found=<n> blocks=<n>`.
- Pace per rule 3.1, 1-2 tabs. Block on a host: stop that host only, write its remaining rows `not_found`
  (reason `blocked proxy <PROXY>`), move to the next host. Never retry from another proxy.
- Do not commit. Do not stop to ask.
Last line: `DONE small p<PROXY>: <hosts done>/<hosts>, rows <n>, found <n>, blocks <n>`.
