# Harness review — 2026-12-06 10:47 UTC

8 pass · 3 warn · 1 fail

| signal | state | detail |
|---|---|---|
| agents.md | warn | 303 lines (>130) — over the ~120-line budget; move detail into the doc it points at |
| replay | pass | full-stack replay catches a regression arm-only misses |
| suite | pass | 22 tasks, base 65/66 (0.98) on 22/22 tasks 4.0d ago |
| delegation | pass | 494 dispatches, 249 without verdict, 0 stale (>7d); roster bulker, debator, integrator, redteam, scout, tester, verifier, worker |
| memory | warn | brief 1005/1100 tok (91%), 599 knowledge row(s) + 46 digest(s), last digest 6d ago; cut KEY LESSONS / PREFERENCES 3/10; RECENT 5/8; OPEN PDSA 0/2 — consolidation due |
| guards | fail | pi-preflight failing after 1917s: FAIL probe      DUE research-harness-for-weaker-and-c-2c0ac6 — review-by 2026-12-06, still not falsified; FAIL tools      pi-tool check exceeded its 1800s budget (last measured suite in events/tool-check.json) — trim the slowest pins, don't raise the number |
| timers | pass | enabled: pi-agenda.timer, pi-burn.timer, pi-frantic.timer, pi-mind.timer, pi-publish.timer, pi-review.timer, pi-ring.timer, pi-selfimprove.timer |
| skills | pass | 27 skill(s) with valid frontmatter |
| vendor | warn | 37 new commit(s), head f72828b19631, version 1.3.2 |
| publish | pass | last attempt 0.1d ago — plan: outside the 08:00-22:00 local posting window (it is 04:xx); 1/2 in 7d |
| pdsa | pass | 6 open cycle(s) |
| mind | pass | 34 episodes (creativity:13, curiosity:21), last 0.5d; report 0d; lit refresh 21d |

## ACTIONS

- trim AGENTS.md back under ~125 lines
- mem consolidate --digest (weekly, or past 150 live memories)
- fix the failing preflight check before anything else
- bin/pi-skills update --dry-run, then follow upstream/PROTOCOL.md

## Standing questions (answer in one line each next session)

- What did the last three sessions do that the rules here do not mention?
- Which doc, skill, agent or arm has not been used since it was written?
- Which rule did I break this week, and is the guard executable or a promise?
