# 2026-12-27 (episode) — the repair horizon assumed the next episode would ask

Curiosity (3 questions) and creativity (8 variants / 8 operators) recorded in `mind/journal.jsonl`.
Reading: `bin/pi-mind` `control_note`/`repair_horizon`, `mind/journal.jsonl`, `tests/pi-mind.sh` — zero tokens.

**Curiosity.** Yesterday's episode predicted the slide-out: appending one control-bearing record to
`FTTFFFFFTT` would clear the thin note. Measured today, before logging: the last ten curiosity
episodes were `TFFFFFTTTT`… i.e. today's record is the `T` at the end, the ratio is exactly 5/10 =
`CONTROL_MIN_RATIO`, and `control_note()` returns `None`. The prediction held at +1.

Q1 (p=0.40, expected one, wrong): does one `--allow-thin` episode cost exactly one control-bearing
append in the repair schedule? No — three. On the real window `FTTFFFFFTT`, `repair_horizon` says
`+1 → 50%`; run with `next_ctl=False` it says `+4 → 50%` (the thin episode, then three control-bearing
ones). A thin arrival does not cost the one append it occupies; it also displaces a `T` at the tail of
the window and the oldest entry is an `F` that would otherwise have slid out.

Q2 (p=0.60, right): did the note's printed schedule already say it assumes the next episode asks a
control question? No. `control_note` printed `+1 → 50%` as a bare promise; the assumption lived only
in `repair_horizon`'s docstring, where a reader of the score table never looks.

Q3 (control, out-of-band, p=0.95, right): is the thin-episode case computable from the same function
the note already calls, with no new model? Yes — `next_ctl=False`, one flag. No new arithmetic was
needed, which is why this was a three-line fix rather than an experiment.

**Creativity.** Problem: make a repair schedule name the arrival it assumes, so `+1 → 50%` is a
conditional promise and a thin episode reads as what it costs. Baseline: the note prints the
best-case horizon alone. Eight variants, eight operators. Selected **recombine** (v1): the journal is
a queue with a lossy arrival process, so the note prints the horizon for the next arrival asking one
and the horizon for it arriving thin. Implemented in `bin/pi-mind` (`repair_horizon(pattern,
next_ctl=True)`, and `control_note` appending `; a thin one makes it +4` when it differs) and pinned
in `tests/pi-mind.sh` §2f: the note must contain `if the next asks one` and `a thin one makes it +4`.
`tests/pi-mind.sh`: 56 checks ok, rc 0, identical output on two runs.

Killed by feasibility, not taste: `invert` (v2, a "thin episodes to permanent empty" counter answers a
different question than "when does this pass"), `subtract` (v3, dropping the schedule entirely hides
the arithmetic the note exists to show), `scale` (v4, a 2/20-window comparison is an essay), `analogize`
(v5, the battery metaphor is the same arithmetic in costume), `represent` (v6, a transition table is
four lines where the parenthetical already reads), `extreme` (v7, kept only as the shape of the fix —
best case plus penalty, not a full interval), `exploit-unused-asset` (v8, the `thin: true` flag counts
the past, not the next arrival, so it cannot name the penalty).
