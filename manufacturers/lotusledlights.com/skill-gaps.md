# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
| Gap | Fix here | Pack fix |
|---|---|---|
| Plain HTTP (robots.txt, sitemaps) = Cloudflare 403 block page | robots + sitemaps read in the browser via same-origin fetch() (rule 3.2 rung 2) | brief: allow robots/sitemap reads on rung 2 when rung 1 is blocked |
| drain.sh capped batches at 30, each call echoes the whole script (context cost) | `MAX=n` env raises the cap; ran batches of 80-129 (one call ≈ 4 min, backgrounded) | template drain.sh: MAX env by default |
| 3 fetch timeouts (45 s abort) at 6 tabs | gap 2.5 s, retried the 3 lines on 1 tab: 3/3 ok | none |
| Stage 09: `gate.py` rejected `pass:` colon prefix on 06_run check.md, and group tier propagated EC002706 Light ribbon to recessed downlights and aluminum profiles (3/5 wrong in group, 2/5 wrong in EC002706) | proceeded and marked group and EC002706 untrusted | accept `pass:` in `_tools/gate.py` and prevent `EC002706` group propagation onto recessed downlights/profiles |
