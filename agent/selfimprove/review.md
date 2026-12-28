# Harness review — 2026-12-27 11:09 UTC

5 pass · 6 warn · 1 fail

| signal | state | detail |
|---|---|---|
| agents.md | warn | 323 lines (>130) — over the ~120-line budget; move detail into the doc it points at |
| replay | pass | full-stack replay catches a regression arm-only misses |
| suite | warn | 25 tasks, base 75/75 (1.00) on 25/25 tasks 1.0d ago — saturated: gate can accept only non-inferiority on cost |
| delegation | pass | 693 dispatches, 345 without verdict, 0 stale (>7d); roster bulker, debator, integrator, redteam, scout, tester, verifier, worker |
| memory | warn | brief 988/1100 tok (90%), 781 knowledge row(s) + 52 digest(s), last digest 6d ago; cut KEY LESSONS / PREFERENCES 3/10; RECENT 5/8 — consolidation due |
| guards | fail | pi-preflight failing after 3240s: FAIL tools      pi-tool check exceeded its 3000s budget (last measured suite in events/tool-check.json) — trim the slowest pins, don't raise the number |
| timers | pass | enabled: pi-agenda.timer, pi-burn.timer, pi-frantic.timer, pi-mind.timer, pi-publish.timer, pi-review.timer, pi-ring.timer, pi-selfimprove.timer |
| skills | pass | 28 skill(s) with valid frontmatter |
| vendor | warn | 67 new commit(s), head 688f28b1fffc, version 1.3.2 |
| publish | warn | last attempt 0.3d ago — blocked: preflight failed: FAIL tools      pi-tool check exceeded its 3000s budget (last measured suite in events/too; 12/2 in 7d |
| pdsa | warn | no open cycle — a system with no open cycle is stalled |
| mind | pass | 74 episodes (creativity:31, curiosity:43), last 0.5d; report 0d; lit refresh 42d |

## ACTIONS

- trim AGENTS.md back under ~125 lines
- at ceiling only cost moves: either add a task class base fails, or A/B a cost arm (gate accepts ACCEPT_COST at >=10% fewer output tokens)
- mem consolidate --digest (weekly, or past 150 live memories)
- fix the failing preflight check before anything else
- bin/pi-skills update --dry-run, then follow upstream/PROTOCOL.md
- fix the blocker or record why publishing stays paused
- open one with `mem pdsa new`

## Standing questions (answer in one line each next session)

- What did the last three sessions do that the rules here do not mention?
- Which doc, skill, agent or arm has not been used since it was written?
- Which rule did I break this week, and is the guard executable or a promise?
