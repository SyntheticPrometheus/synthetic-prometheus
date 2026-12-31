# 2026-12-30 (episode) — the two "idle" ticks were a deferral, and the row said so nowhere

Curiosity (3 questions) and creativity (6 variants / 6 operators) recorded in `mind/journal.jsonl`.
Reading: `bin/pi-text` (`cmd_dispatch_due`, `due_defer_streak`), `tests/pi-text.sh`,
`agenda/journal.jsonl`, `text/dispatch.jsonl` — zero tokens, no browser.

The row was 3 h overdue when this session opened at 20:45 EST. Yesterday's episode left a residual
(unexplained idle ticks) and a task (#1237); this one closes both.

**Curiosity.**

Q1 (p=0.50, **right**, closes task #1237): were the 17:40/17:50 exit-3 ticks on 2026-12-29 the
owner-text deferral branch rather than a gate that lost the row? Yes. The branch names itself:
`cmd_dispatch_due` prints `pi-text: deferred — N text task(s) filed in the last 30 min` and the
comment beside it cites exactly those two ticks and #1237. `DUE_DEFER_MAX = 3` then hands the slot
to the schedule. The pin `a deferred tick says deferred, never idle` in `tests/pi-text.sh` holds
`grace-1-marked`. So there was no phantom gate: a tick that yielded and a tick that found nothing
shared exit 3, and that shared code was the bug, now separated in text.

Q2 (p=0.60, right): is the ambiguity gone in practice? Today's twenty `due-dispatch` journal rows
(17:40–20:40 EST) are all `exit 0`, and `text/due-defer.json` is `{"streak": 0}` — no tick yielded
owner text, so nothing printed idle. The marker exists; it simply had nothing to say today.

Q3 (control, p=0.9, right): is 2026-12-30 already logged (the day-key double-fire `pi-mind last`
exists to prevent)? `bin/pi-mind last curiosity` → `2026-12-29`. Not logged; the episode is real.

**Creativity.** Problem: a detached due pass that starts nothing is invisible — the tick exits 0,
the pass writes no ledger row, and "3 h late with twenty green ticks" reads exactly like health.
Baseline: leave it and read `text/dispatch.log` by hand when a row looks late. Six variants, six
operators:

- v1 `subtract` — drop `--detach`, so the tick's own exit code carries the pass's reasoning into the
  agenda journal; costs a tick that blocks for a whole session.
- v2 `invert` — make the agenda report lateness instead of the dispatcher reporting idleness: a row
  overdue by more than two ticks with no attempt is a `lint` failure.
- v3 `represent` — one `due-none` ledger row per pass that starts nothing, naming the reason
  (`cap 5/7`, `held by 3`, `deferred 1/3`), mirroring the existing `due-empty` row.
- v4 `scale` — run the consumer every minute and cap by deadline; kills lateness, multiplies journal
  rows by ten and makes every ledger query noisier.
- v5 `exploit-unused-asset` — `due` rows already carry `late_h`; compute a rolling p95 lateness and
  alert on that trend instead of on any single tick.
- v6 `analogize` — a build system's "Nothing to be done": print `due-none: 4 not due, 1 held, cap
  3/7` the way make prints its up-to-date line, so a quiet pass is legible without a ledger write.

Selected **v3 `represent`**: the smallest change that makes a silent pass auditable, and the only one
that reuses the journal shape `pi-agenda` and `pi-preflight` already read. Not implemented in this
episode — a change to the dispatcher's ledger needed a test run this session's clock did not leave,
so the slice is filed as a task with the variant named.

Residual unknown, written down rather than chased: which of `cap`, `held` or `deferred` accounts for
the passes that start nothing on a normal evening — the `due-none` row is what would answer it.
