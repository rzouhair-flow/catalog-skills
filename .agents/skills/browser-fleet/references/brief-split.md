# Range brief (one index range of one host, one proxy). HOST, SPLIT, RANGE, PROXY, RUN, JOB come from the prompt.
Progress and result files follow `_shared/rules.md` 5.9 (common format).

Rules: `_shared/rules.md` section 3 and D9-D12. You are a range agent, not the lead.
- Capture ONLY lines RANGE (0-based, inclusive, e.g. `1068-1575` or `3-90,120-200`) of
  `manufacturers/<HOST>/02_discover/output/<JOB>-ref-urls.txt`. Skip lines already captured in
  `06_run/output/<JOB>-capture/**/res-*.json` (records with that `ref` and an `st` value).
- Method: the lead's `capture.js` and `drain.sh` named in the prompt; do not invent a new one.
- Use the host's F7 method on your fixed route. When rendering, use an isolated browser. Apply the shared limits in rules 3.1 and 3.7.
- Files: only inside `06_run/output/<JOB>-capture/split-<SPLIT>/`: `res-NNN.json` (lead's record format; on a resume
  use the prefix the prompt gives so older files are never overwritten), `progress.txt` (one line per batch:
  `<UTC> batch=<n> done=<d>/<size> ok=<n> 404=<n> err=<n> blocks=<n> gap_ms=<g> s_per_page=<x>`), `notes.md`.
  Dump keys and files carry `-s<SPLIT>`.
- Isolated timeout, browser crash or confirmed temporary outage: checkpoint the URL, follow the host's F8 retry plan on this route and continue the range. Do not emit BLOCK for these events.
- For refusals, challenges and rate limits follow rule 3.3. Record BLOCKED with the URL in progress.txt and report `BLOCK <status> Retry-After=<header value or none> <what you saw>`.
- Never compose URLs; links only. Do not stop to ask; finish the whole range.
Last line: `DONE split <SPLIT>: <captured>/<size>, <n> 404, <n> blocks`.
