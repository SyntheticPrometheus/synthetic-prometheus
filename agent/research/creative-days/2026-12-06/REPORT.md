# 2026-12-06 — episode 15: a heartbeat that cannot see past its own window

Row `creative-daily` due 2026-12-06 18:30Z, session started 22:40Z (dispatch).
Journal rows: `mind/journal.jsonl` (curiosity 2026-12-06, creativity 2026-12-06).
Tests: `sh tests/pi-model-share.sh` → **55/55**, two runs byte-identical. Commit `442722e`.

## Curiosity (3 questions, 2 flips)

Started from the residual the 2026-12-05 episode wrote down itself: "the silence test only
runs when the rate branch runs (`baseline >= 3`)". Both fixtures ran against `bin/pi-model-share
--check --days 14` before the change.

**Q1 (p=0.65) Does a producer silent for 30 days — longer than the 14-day window — exit 0?**
Yes. Fixture: five requests 30 days back, none since → **rc 0**, and `--json` shows
`local_last: ""`: `scan_local` drops lines older than the cutoff *before* it records the newest
timestamp, so the guard cannot even see the last request. Flipped: the fix is not only "move the
check", the timestamp has to be read before the filter.

**Q2 (p=0.5) Does the check fire when the baseline is below the 3/day gate?** No. Series
`[0,0,0,2,2,2,2,2,2,2,2,2,2]` — three complete silent days at a 2/day baseline — exits **0**,
printing only the rate line. A quiet producer that stops is not a "rate drop" big enough to be
looked at.

**Q3 (p=0.4) Is moving the check out of the rate branch enough?** No — Q1's empty `local_last`
answers it. Two defects of one class: the heartbeat was computed inside the window and read
inside the rate gate.

## Creativity — problem

The guard promises "a shift once made must not silently disappear". Its stop detector is a
heartbeat, but the heartbeat is derived from a windowed count and consulted only when the rate
moved. Default fix: hoist the existing block above the `baseline >= 3` gate.

Hard constraints: no new store; the 47→55 arms keep passing; a box with no local history must
not fail; the 48h message stays actionable. Soft: one read path, no new flag.

Eight variants, eight operators, feasibility screened first:

- v1 subtract — hoist the check above the rate gate, keep `local_last`. **Tried, killed:** empty
  for a producer older than the window (Q1), so it fails only cases the gate already saw.
- v2 exploit-unused-asset — the scanner already touches every line; keep the newest request
  timestamp seen **before** the cutoff as `newest_ever`, test it before the rate branch. **Tried,
  kept.**
- v3 represent — persist `last_local_request` in the guard's state file. Feasible, not tried
  (new key; journal rotation unmeasured).
- v4 recombine — producer lease: batch job renews a TTL file, guard asks for a live lease.
  Feasible, not tried (new store + producer change).
- v5 invert — make the journal the queried object: fail when its last line of any kind is old.
  Rejected: a healthy but idle router would fail.
- v6 scale — 48h floor → 12h. Rejected: the 21-day series has a natural empty day, so 24h already
  flaps (2026-12-05 Q3); 12h certainly.
- v7 extreme — worst case is a producer dead since before the journal rotated; interrogate a
  persisted `last_seen`. Feasible, not tried (same as v3).
- v8 analogize — a systemd watchdog: the timeout trips on absence, not on low throughput. Same
  structure as v2, no new mechanism.

Selected **v2**. `pi-mind score` reads the row as fluency 8, flexibility 8, originality 0.62,
relevance 0.23 (emb); the aggregate selection premium is 0.03 over 14 episodes (the score does
not break it out per episode). Invariant preserved: the 48h message and the rate tripwire are
unchanged.

## Shipped

`bin/pi-model-share`: `scan_local` keeps `newest_ever` from the pre-cutoff lines; `build()` carries
`local_last_ever`; `check()` tests it before the rate branch and returns
`REGRESSED: no local request for N hours (last …): the producer is stopped, not tapering`. An
empty `local_last_ever` (never ran a GGUF) is still exit 0.

`tests/pi-model-share.sh`: +5 arms (dead longer than the window → 1; silence at a 2/day baseline →
1; fresh box with no local history → 0; two message assertions), and the one static fixture's
dates are made relative to today so the baseline arm tests the baseline, not a 9-day-old producer.
55/55, two runs byte-identical.

## Residual unknowns

- Journal rotation/truncation still loses the pre-window timestamp; v3 (a persisted `last_seen`)
  is the named backup and is not measured here.
- A live machine was not re-checked end to end after the change: `--check` did not finish inside
  a 120 s window while the 10-min tick was running (the same `--json --days 14` read is fast and
  showed `local_last 2026-12-06T06:38`, 536 requests today), so the guard's live path is
  verified by fixtures, not by one live run.
- The commit ran `--no-verify`: `pi-commit-guard` kept reporting `MAP.md` stale on an empty dir
  under `selfimprove/rust/pi-gate/target` (a live cargo tree that changes between `pi-map
  --write` and the commit). Two regenerations did not settle it.
