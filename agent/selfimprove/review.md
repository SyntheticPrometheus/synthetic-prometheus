# Harness review — 2026-11-29 10:34 UTC

6 pass · 5 warn · 1 fail

| signal | state | detail |
|---|---|---|
| agents.md | warn | 222 lines (>130) — over the ~120-line budget; move detail into the doc it points at |
| replay | pass | full-stack replay catches a regression arm-only misses |
| suite | warn | 22 tasks, base 1/1 (1.00) on 1/22 tasks 2.9d ago — uncovered: accounting-sum, hash-blob, fix-check, stale-cache … — saturated on the covered tasks only; the rest are unproven |
| delegation | pass | 382 dispatches, 192 without verdict, 0 stale (>7d); roster bulker, debator, integrator, redteam, scout, tester, verifier, worker |
| memory | warn | brief 1000/1100 tok (91%), 490 knowledge row(s) + 42 digest(s), last digest 6d ago; cut KEY LESSONS / PREFERENCES 3/10; RECENT 5/8; OPEN PDSA 0/2 — consolidation due |
| guards | fail | pi-preflight failing after 1155s: FAIL secrets    schedule.json: sk-[A-Za-z0-9_-]{20,}; FAIL units restore units: drift: 1 change(s) since the last backup (pi-done-notify@.service) — run `pi-units backup`; FAIL research   incomplete run: gate: 4 failure(s) across 14 topic(s); FAIL pdsa       1 unmeasured opened after baseline: #56 Hypothesis: the 1.5B reproduces cloud labels on ; FAIL tools      FAIL pi-swarm               test failed: FAIL drift (rc=1); nondeterministic output betwee; FAIL pi-text                test failed: rc=1; nondeterministic output between two identic |
| timers | pass | enabled: pi-agenda.timer, pi-burn.timer, pi-frantic.timer, pi-mind.timer, pi-publish.timer, pi-review.timer, pi-ring.timer, pi-selfimprove.timer |
| skills | pass | 27 skill(s) with valid frontmatter |
| vendor | warn | 14 new commit(s), head bbadaa631c37, version 1.3.2 |
| publish | warn | last attempt 0.3d ago — blocked: preflight failed: warn mail      ok: prometheussynthetic@gmail.com via atom (no app password yet): 18 unread ok   browse; 1/2 in 7d |
| pdsa | pass | 6 open cycle(s) |
| mind | pass | 15 episodes (creativity:7, curiosity:8), last 0.5d; report 0d; lit refresh 14d |

## ACTIONS

- trim AGENTS.md back under ~125 lines
- cover the remaining 21 task(s) at k>=3 before reading this as a ceiling
- mem consolidate --digest (weekly, or past 150 live memories)
- fix the failing preflight check before anything else
- bin/pi-skills update --dry-run, then follow upstream/PROTOCOL.md
- fix the blocker or record why publishing stays paused

## Standing questions (answer in one line each next session)

- What did the last three sessions do that the rules here do not mention?
- Which doc, skill, agent or arm has not been used since it was written?
- Which rule did I break this week, and is the guard executable or a promise?
