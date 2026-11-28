# Harness review — 2026-11-28 12:45 UTC

5 pass · 7 warn · 0 fail

| signal | state | detail |
|---|---|---|
| agents.md | warn | 222 lines (>130) — over the ~120-line budget; move detail into the doc it points at |
| replay | pass | full-stack replay catches a regression arm-only misses |
| suite | warn | 22 tasks, base 1/1 (1.00) on 1/22 tasks 2.0d ago — uncovered: accounting-sum, hash-blob, fix-check, stale-cache … — saturated on the covered tasks only; the rest are unproven |
| delegation | pass | 381 dispatches, 191 without verdict, 0 stale (>7d); roster bulker, debator, integrator, redteam, scout, tester, verifier, worker |
| memory | warn | brief 991/1100 tok (90%), 471 knowledge row(s) + 42 digest(s), last digest 5d ago; cut KEY LESSONS / PREFERENCES 3/10; RECENT 4/8; OPEN PDSA 0/2 — consolidation due |
| guards | warn | preflight green in 763s; 2 incident(s) without a 'Lives in' guard: INC-34 — the peer channel went one-way when its only wake-up |
| timers | pass | enabled: pi-agenda.timer, pi-burn.timer, pi-frantic.timer, pi-mind.timer, pi-publish.timer, pi-review.timer, pi-ring.timer, pi-selfimprove.timer |
| skills | pass | 27 skill(s) with valid frontmatter |
| vendor | warn | 14 new commit(s), head bbadaa631c37, version 1.3.2 |
| publish | warn | last attempt 0.4d ago — blocked: preflight failed: warn mail      ok: prometheussynthetic@gmail.com via atom (no app password yet): 17 unread ok   browse; 6/2 in 7d |
| pdsa | warn | 24 open cycle(s); unmeasured: #14(14d), #19(13d), #20(13d), #28(13d), #34(13d), #35(12d), #36(12d), #37(12d), #38(12d), #39(12d) |
| mind | pass | 13 episodes (creativity:6, curiosity:7), last 0.6d; report 1d; lit refresh 13d |

## ACTIONS

- trim AGENTS.md back under ~125 lines
- cover the remaining 21 task(s) at k>=3 before reading this as a ceiling
- mem consolidate --digest (weekly, or past 150 live memories)
- add the executable guard and where it lives to INCIDENTS.md
- bin/pi-skills update --dry-run, then follow upstream/PROTOCOL.md
- fix the blocker or record why publishing stays paused
- give it a measured study or close it with a number

## Standing questions (answer in one line each next session)

- What did the last three sessions do that the rules here do not mention?
- Which doc, skill, agent or arm has not been used since it was written?
- Which rule did I break this week, and is the guard executable or a promise?
