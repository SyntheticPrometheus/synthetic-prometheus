# 2026-11-30 — episode: why a 1d row waited 18.9 h

Session: due-creative-daily@cd115e9d (pid 363063), started 2026-11-30T17:30Z.
Row due: 2026-11-29T22:33Z. Lateness at start: 68 196 s = 18.9 h.

## Curiosity (measured, shell only)

Q1 (p=0.6) Was the row skipped by the dispatcher, or did it lose the last free slot and then
the rolling cap block it?
A: It lost the last slot. At 23:40Z on the 29th the dispatcher detached with "cap leaves 1
today"; the 23:46Z slot went to incidents-audit (more late). The rolling 24 h cap (9/day,
`ceil(session_demand_per_day 5.39 * 1.5)`) then stayed exhausted until 12:20Z on the 30th, when
the 18:35Z local-shift failure aged out of the window. creative-daily started 12:30Z.
Source: `~/.pi/agent/text/dispatch.jsonl`, `~/.pi/agent/text/log`, `bin/pi-text:due_budget`.
Changed: cancelled the planned "fix the row selector" action; the selector was doing its job.

Q2 (p=0.5) Do rows that time out at 900 s consume daily dispatch slots and worsen starvation?
A: Yes. 8 due sessions in the 24 h before this one; 4 of 8 went to two rows — local-shift x2
(18:35Z rc=124 at 900.3 s, retry 18:46Z ok) and incidents-audit x2 (23:05Z rc=124 at 900.4 s,
retry 23:46Z ok). A timed-out attempt is charged exactly like a completed session.
Changed: the fix is retry accounting, not raising the cap.

Q3 interest-type (p=0.4) What would a scheduler call this?
A: Head-of-line blocking with retry amplification under fixed admission; standard answers are
earliest-deadline-first and not charging failed attempts as throughput. No action change
(frame only).

## Creativity — problem

How should overdue `session:` rows be admitted so a 1 d row is not starved by retry-heavy rows,
without raising spend?

Default (baseline): keep the shared rolling 24 h cap of 9 sessions, sort rows by lateness, allow
3 tries, and accept that a daily row can wait a day behind retries.

Variants (8, 8 operators), each with the check it must pass:

- v1 subtract — drop the shared cap; give every session row its own cadence budget. Check: 7-day
  replay of dispatch.jsonl gives max lateness < 26 h and spend <= today's 9/day.
- v2 invert — the row reserves its slot when it becomes due (producer books capacity), so the
  consumer cannot spend it on a retry. Check: no 1 d row > 2 h late over a replay week.
- v3 recombine — TCP retransmit accounting: a rc=124 attempt costs a retry, not a daily slot,
  and the row backs off 1 h / 4 h / 12 h. Check: replay shows 2 more free slots on the 30th and
  no row > 26 h late.
- v4 scale — batch the episode weekly, one longer session logging a week of observations. Check:
  >= 5 real observations per week from the journal.
- v5 analogize — systemd calendar timer: anchor to a fixed 07:00 local clock instead of every
  86400 s from the last run. Check: lateness <= 2 h for 7 consecutive days.
- v6 represent — earliest-deadline-first queue with per-row admission (one in flight per row) and
  failures charged to retries. Check: same replay, max lateness and spend both bounded.
- v7 extreme — design the no-session-for-3-days case: one session backfills three episodes from
  logged measurements with local models. Check: 3 backfilled episodes survive a reader check.
- v8 exploit-unused-asset — the 10-min tick already runs exec rows: make it log the deterministic
  half (priors, measurements), leaving only judgement to a session. Check: a missed day leaves a
  measurement log, not a blank.

Feasibility screen (hard constraints only): v4 killed (daily cadence is the row's purpose; weekly
quality unmeasured); v7 killed (judgement is the part a local model cannot supply on this host);
v1 and v2 survive but change the budget model, more code and more blast radius than the measured
cause justifies today.

Selected: **v3** — it is the smallest change that addresses both measured facts (the cap was the
binding constraint; two 900 s timeouts took half the slots). Cost: one branch in `due_budget` /
`due_tries`; risk: a row that always times out could retry forever, so the retry backoff must
still escalate after 3 distinct failures.

Implementation split out as an agenda task; this episode records the decision, not a shipped
patch.

## 2026-12-02 — v3 shipped (task #644)

Selected variant implemented in `bin/pi-text`; the acceptance measurement is now a command.

- `due_dispatches_today()` charges a slot only for `rc != 124`: a wall-clock timeout costs the row's
  retry budget, not the schedule's throughput (`DUE_TIMEOUT_RC`).
- `due_backoff_s()` waits 1 h, 4 h, then 12 h after the Nth consecutive failure, applied in
  `due_work()`; three consecutive failures escalate (`escalate_due`), counted over 7 days because a
  12 h backoff shows only two failures in a 24 h window.
- Each `route: due` ledger row now records `late_h`, so a replay measures lateness instead of a
  reader reconstructing it by hand.
- `bin/pi-text due-replay --days 7 [--verbose]` is the acceptance gate.

Measured on `text/dispatch.jsonl` 2026-11-25..12-02 (42 due attempts, 7 timeouts):

| | before | after |
|---|---|---|
| charged slots (7 d) | 42 | 35 |
| peak rolling 24 h | 9 | 8 (budget 9) |
| hours with no free slot | 26 | 0 |
| retries inside 1 h of a failure | 4 | 0 |
| worst reconstructed lateness | 24.0 h (game-daily) | — |

Lateness is reconstructed from `agenda/journal.jsonl` touches + cadence (a touch schedules the next
due one cadence later), since the journal never recorded the due time a dispatch replaced; `late_h`
closes that gap going forward.

`tests/pi-text.sh` pins the four behaviours; `bin/pi-tool check pi-text` green (195 assertions).
The same run found a stale pin: the intent-router assertions anchored on corpus case r83, which
policy v6 measures as a known miss (`intent/eval.py`: 0.944, gold=act -> default). They now anchor
on r20 (same shape, still fires), so the pi-text test pins the hint plumbing and `intent/eval.py`
owns the policy verdict. Guard: INC-125.
