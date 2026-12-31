# Small hosts on a fixed route
Progress and result files follow `_shared/rules.md` 5.9 (common format).

Run independent hosts concurrently with isolated output and browser state.
For each host follow `.agents/skills/browser-fleet/references/brief-lead.md`
(REF = `<RUN>/by-host/<host>.json`; small site: prove the route on REF pages in 05, then capture all).
- After each host write one line to `<RUN>/small-p<PROXY>.txt`:
  `<UTC> <host> rows=<n> found=<n> page_only=<n> not_found=<n> blocks=<n>`.
- Apply rule 3.3. Continue independent work while rate-limited requests wait.
- Do not commit. Do not stop to ask.
Last line: `DONE small p<PROXY>: <hosts done>/<hosts>, rows <n>, found <n>, blocks <n>`.
