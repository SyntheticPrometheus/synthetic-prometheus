# Harness review — 2026-12-13 10:58 UTC

7 pass · 3 warn · 2 fail

| signal | state | detail |
|---|---|---|
| agents.md | fail | 329 lines, 1 referenced path(s) missing: key.json |
| replay | pass | full-stack replay catches a regression arm-only misses |
| suite | pass | 25 tasks, base 73/75 (0.97) on 25/25 tasks 2.5d ago |
| delegation | pass | 510 dispatches, 257 without verdict, 0 stale (>7d); roster bulker, debator, integrator, redteam, scout, tester, verifier, worker |
| memory | warn | brief 994/1100 tok (90%), 667 knowledge row(s) + 49 digest(s), last digest 6d ago; cut KEY LESSONS / PREFERENCES 3/10; RECENT 5/8; OPEN PDSA 0/2 — consolidation due |
| guards | fail | pi-preflight failing after 2601s: FAIL review budget bin/pi-review allows preflight 3300s but the last full suite took 2269s — the guards signal fails as a 'timeout' before it reads any check; raise PREFLIGHT_TIMEOUT; FAIL research   incomplete run: gate: 1 failure(s) across 27 topic(s); FAIL probe      DUE research-hutter-prize-asymmetric-b79329 — review-by 2026-12-13, still not falsified; DUE research-knuth-claude-cycles-expl-52ba79 — review-by 2026-12-13, still not falsified; DUE research-knuth-claude-cycles-veri-a1a44e — review-by 2026-12-13, still not falsified; FAIL pdsa       1 unmeasured opened after baseline: #60 Hypo |
| timers | pass | enabled: pi-agenda.timer, pi-burn.timer, pi-frantic.timer, pi-mind.timer, pi-publish.timer, pi-review.timer, pi-ring.timer, pi-selfimprove.timer |
| skills | pass | 28 skill(s) with valid frontmatter |
| vendor | warn | 51 new commit(s), head 7dd7987c1ed6, version 1.3.2 |
| publish | warn | last attempt 0.3d ago — blocked: preflight failed: FAIL review budget bin/pi-review allows preflight 3300s but the last full suite took 2269s; FAIL units; 1/2 in 7d |
| pdsa | pass | 3 open cycle(s) |
| mind | pass | 42 episodes (creativity:17, curiosity:25), last 0.5d; report 0d; lit refresh 28d |

## ACTIONS

- fix or drop the dangling reference(s): key.json
- mem consolidate --digest (weekly, or past 150 live memories)
- fix the failing preflight check before anything else
- bin/pi-skills update --dry-run, then follow upstream/PROTOCOL.md
- fix the blocker or record why publishing stays paused

## Standing questions (answer in one line each next session)

- What did the last three sessions do that the rules here do not mention?
- Which doc, skill, agent or arm has not been used since it was written?
- Which rule did I break this week, and is the guard executable or a promise?
