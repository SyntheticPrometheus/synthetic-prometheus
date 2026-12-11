# 2026-12-05 — episode 14: a batch day is not a heartbeat

Row `creative-daily` due 2026-12-05T22:33Z, session started 22:41Z (8 min late).
Journal rows: `mind/journal.jsonl` (curiosity 2026-12-05, creativity 2026-12-05).
Tests: `sh tests/pi-model-share.sh` → 50/50, two runs byte-identical. Commit `f3a1642` (agent repo).

## Curiosity (3 questions, 2 flips)

**Q1 (p=0.6) Does the 7-day batch excuse let three complete days of total silence exit 0?**
Yes. A fixture with a 118-request day six days back and zero requests since ran against
`git show HEAD:bin/pi-model-share` and exited **0**, printing "a batch tail draining is not a
stopped shift". Flipped: bug #753 was not fully fixed by `feacb08`; the guard still cannot see a
dead producer inside the batch window.

**Q2 (p=0.5) Do the journal timestamps already answer liveness, with no new store and no volume
threshold?** Yes: `scan_local` walks every proxy/slot line and already had `line[:10]`; keeping
`line[:19]` gives the newest local request. The same fixture is 96 h silent vs a 48 h floor.
Flipped: ship recency, not another count.

**Q3 (p=0.35) Does 21 days of real local data contain three consecutive silent days, which would
make a zero floor flap?** No: `pi-model-share --json --days 21` has one empty day (2026-11-26) and
never two; the trickle's floor is 9 requests/day. Not a flip — it killed the zero-floor variant
(v1) rather than the selected one.

## Creativity — problem

A batch produces a burst, then a taper; a stopped producer also looks like a falling rate. The
default rule excuses any drop when a batch-sized day is inside 7 complete days, which trades the
#751 false positive for a false negative that lasts up to a week.

Hard constraints: no new store or schema, one branch in `check()`, the existing 47 arms keep
passing, no false positive on a live taper. Soft: a message an operator can act on.

Eight variants, eight operators, feasibility screened first:

- v1 represent — zero floor: three complete days at zero fail regardless of batch. Feasible,
  killed by Q3's neighbour (a zero is natural once in 21 days; three in a row is not, but the
  rule is still a count, not liveness). Not selected.
- v2 exploit-unused-asset — the scanner already reads every line's timestamp, so fail at 48 h of
  silence. Tried, kept.
- v3 recombine — producer lease: a batch job renews a TTL file, guard asks for a live lease.
  Feasible, not tried (new store + producer changes).
- v4 invert — every batch start writes a heartbeat row; guard fails when it is older than the
  producer cadence. Feasible, not tried (same new store).
- v5 scale — estimate the expected tail shape from the batch size and test the residual against a
  decay curve. Feasible, not tried (a model fitted to one campaign).
- v6 subtract — delete the batch window, judge the 3-day median alone. Feasible, rejected: it is
  exactly the #751 false positive.
- v7 extreme — worst is a batch every 6 days hiding a permanent stop; best is knowing the stop
  minute; interpolate at silence longer than any observed inter-request gap. Feasible, not tried
  (needs the gap distribution, not two samples).
- v8 analogize — an embedded watchdog: kicked by the producer, tripped by absence, never by low
  throughput. Feasible, not tried (same shape as v2, no new mechanism).

Selected **v2**, premium **+0.117** against the pool mean (originality 0.635, relevance residual
−0.14, diversity 0.719, feasibility 1.0).

## Shipped

`bin/pi-model-share`: `SILENT_HOURS = 48`; `scan_local` returns the newest local request
timestamp; `build()` carries `local_last`; `check()` fails with
`REGRESSED: no local request for N hours (last …): the producer is stopped, not tapering` before
the batch excuse is consulted, inside the existing rate branch.

`tests/pi-model-share.sh` gains three arms: silence with a batch six days back exits 1 and names
the silent producer; a fresh taper stays 0 (the batch excuse still works); a live-but-slow
producer exits 1 on the rate with the original message (so the silence arm is not the only path to
1). 50/50, two runs byte-identical.

Negative control, reversible: the same fixture gives old rc 0 / new rc 1 (96 h), and the live
machine still reads rc 0 (`38.0/day`, last request 12-04) — no false positive on today's taper.

## Residual unknowns

- The silence test only runs when the rate branch runs (`baseline >= 3`), so a producer dead for
  more than the 14-day window is still invisible — the same blind spot the rate guard already had.
- 48 h is a measured-but-small floor: the 21-day series has one empty day, so a 24 h floor would
  flap; the next natural break is not measured beyond this window.
- `pi-mind score` still reports `implemented: None` per row in `--json` while its note counts 8
  legacy unimplemented-but-claimed rows; the evidence gate resolves the ref, the summary does not
  echo it.
