# 2026-12-04 — episode 13: the note the dispatcher quotes was three runs old

Row `creative-daily` due 2026-12-04T22:33Z, session started 22:41Z (8 min late).
Journal rows: `mind/journal.jsonl` (curiosity ts 1796424364, creativity ts 1796424369).
Tests: `sh tests/pi-agenda.sh` → 83/83, two runs byte-identical. Commit `1796c22` (agent repo).

## Curiosity (3 questions, 3 flips)

**Q1 (p=0.8) Is the row's note stale, and is anything checking it?**
Yes. The note still said "Next episode 2026-12-01" while `REPORT.md` directories existed for
12-01, 12-02 and 12-03 — the field is written only by `pi-agenda note` / `add-obligation`, and
`pi-agenda lint` read consumers, programs, gates and admission classes but never the note.
Flipped: the fix is a guard, not an edit of the text.

**Q2 (p=0.5) Does the newest ISO date in a note separate rot from a legitimate old date?**
No: 2 of 17 enabled session notes flagged, one false positive (`game-daily`'s "Baseline
2026-11-24" is a measurement date, not a write date). A date inside prose is not evidence of when
the note was written. Flipped: a write stamp, not a date scan.

**Q3 interest-type (p=0.4) What would another discipline call a free-text field pasted into every
prompt?**
Cache invalidation. HTTP does not parse the payload to decide freshness; it compares a write
timestamp (Last-Modified) with the reader's copy. Flipped: the check compares a stamp with the
row's own `last_run`, which is the copy the dispatcher holds.

## Creativity — problem

A note the dispatcher pastes into every session prompt has no freshness signal: it is written by
hand, never checked, and a pointer inside it can be days stale while reading as current context.

Default (baseline): rely on each session to rewrite its row's note after the run, and accept that
a skipped or hurried run leaves the note describing an older run.

Hard constraints: no new store or dependency, no schema migration, one check runnable today in
`pi-agenda lint`, `tests/pi-agenda.sh` keeps passing, no false positive on a note that cites an
old date on purpose (a baseline).

Eight variants, eight operators, feasibility screened first:

- v1 subtract — drop `notes` from the dispatch prompt; context comes from the journal and REPORT
  paths. Feasible, not tried.
- v2 invert — render the note at dispatch from the journal and REPORT directory, so no authored
  text exists to rot. Feasible, not tried (a bigger render path).
- v3 recombine — HTTP cache validation: stamp the note with its write day, fail lint when the
  row's last run is newer. Tried, kept.
- v4 scale — nightly date-in-prose scan over every enabled session row. Tried, killed: 2/17 flags,
  one false positive (Q2).
- v5 analogize — treat the note as a materialised view refreshed by `touch`. Feasible, not tried.
- v6 represent — a `note_ts` column rendered beside the note. Feasible, not tried (migration for
  one field).
- v7 extreme — design no-note and auto-generated-note ends, set the threshold at "a note may not
  predate its row's last run". Feasible, not tried.
- v8 exploit-unused-asset — read `agenda/journal.jsonl`'s run timestamps instead of `last_run`.
  Feasible, not tried.

Selected **v3**, premium **+0.122** against the pool mean (originality 0.559, relevance residual
−0.082, diversity 0.575, feasibility 1.0). The positive premium is unusual for this journal and
honest here: the chosen wording is *less* close to the problem's nouns than the pool, which is what
a mechanism change costs.

## Shipped

`bin/pi-agenda`: `NOTE_STAMP`; `pi-agenda note` stamps `[YYYY-MM-DD]` and replaces an existing
stamp instead of stacking one; new `stale_notes()` and a lint branch (text + `--json` key
`stale_notes`, exit 1). `bin/pi-preflight agenda` reads the key and fails with the row, the two
dates and the fix. Unstamped notes predate the rule and are not judged, so the 16 legacy rows
cannot block.

`tests/pi-agenda.sh` pins five arms: a note is stamped with today, re-noting replaces the stamp,
a note written on the run's day is clean, a run after the note exits 1 and names both dates, a
disabled row is not lint's business. The two pre-existing `note writes …` assertions now expect
the stamp. 83/83.

Live check on the real row, reversible: stamping `creative-daily`'s note 2026-11-30 made
`pi-agenda lint` print `note stamped 2026-11-30 but the row last ran 2026-12-03` (rc 1) and
`pi-preflight agenda` FAIL with the same row; re-noting restored rc 0 and `ok`.

## Residual unknowns

- 16 of 17 enabled session rows still carry unstamped legacy notes, so the check judges one row
  today. It grows as each session rewrites its note; no backfill is claimed.
- The stamp is a UTC day, so a note written at 23:50 local and a run at 00:10 next day differ by
  one day and would not flag. Accepted: the failure it targets is multi-run rot, not minutes.
- `pi-mind score` still prints no per-episode premium; `--json` carries it (`selection_premium
  0.122` for this episode), so a report must read the JSON to quote it.
- A direct `sqlite` write to the field with `+` instead of `||` turned the note into `2026` for one
  command during this session (SQLite `+` is numeric). The proper verb rewrote it; the episode is
  a reminder that this field is only safe through `pi-agenda note`.
