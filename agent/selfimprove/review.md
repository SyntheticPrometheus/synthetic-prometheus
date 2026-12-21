# Harness review — 2026-12-20 11:06 UTC

6 pass · 4 warn · 2 fail

| signal | state | detail |
|---|---|---|
| agents.md | fail | 342 lines, 1 referenced path(s) missing: key.json |
| replay | pass | full-stack replay catches a regression arm-only misses |
| suite | pass | 25 tasks, base 73/75 (0.97) on 25/25 tasks 0.8d ago |
| delegation | pass | 640 dispatches, 319 without verdict, 0 stale (>7d); roster bulker, debator, integrator, redteam, scout, tester, verifier, worker |
| memory | warn | brief 989/1100 tok (90%), 727 knowledge row(s) + 51 digest(s), last digest 6d ago; cut KEY LESSONS / PREFERENCES 3/10; RECENT 5/8; OPEN PDSA 0/2 — consolidation due |
| guards | fail | pi-preflight failing after 3098s: FAIL tools      FAIL pi-guardclass          test failed: rc=1; FAIL slop       slop 0 -> 2 (dup 0, dead 2, orphan 0): delete it or pin it, never raise the baseline; FAIL guards     INCIDENTS.md guard check failed: FAIL promise: inc-217-a-determinism-gate-read-a-race-in-the-pin-not-in-the-tool-2026 names no guard that exists; 1 promise entr(ies), 0 unresolved tree ref(s) of 284 |
| timers | pass | enabled: pi-agenda.timer, pi-burn.timer, pi-frantic.timer, pi-mind.timer, pi-publish.timer, pi-review.timer, pi-ring.timer, pi-selfimprove.timer |
| skills | pass | 28 skill(s) with valid frontmatter |
| vendor | warn | 65 new commit(s), head 6634aff3416b, version 1.3.2 |
| publish | warn | last attempt 0.3d ago — blocked: preflight failed: FAIL tools      FAIL pi-guardclass          test failed: rc=1; FAIL slop       slop 0 -> 2 (dup 0, dea; 1/2 in 7d |
| pdsa | warn | 3 open cycle(s); stale: #55(23d) |
| mind | pass | 57 episodes (creativity:24, curiosity:33), last 0.5d; report 0d; lit refresh 35d |

## ACTIONS

- fix or drop the dangling reference(s): key.json
- mem consolidate --digest (weekly, or past 150 live memories)
- fix the failing preflight check before anything else
- bin/pi-skills update --dry-run, then follow upstream/PROTOCOL.md
- fix the blocker or record why publishing stays paused
- advance or close the stale cycle with its measured result

## Standing questions (answer in one line each next session)

- What did the last three sessions do that the rules here do not mention?
- Which doc, skill, agent or arm has not been used since it was written?
- Which rule did I break this week, and is the guard executable or a promise?
