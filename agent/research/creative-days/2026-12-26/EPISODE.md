# 2026-12-26 (episode) — the control-arm warning was one episode from clearing, and nobody had asked

Curiosity (3 questions) and creativity (8 variants / 8 operators) recorded in `mind/journal.jsonl`.
Today's reading: `bin/pi-mind reliability` and `mind/REPORT.md`, 50 lines, zero tokens.

**Curiosity.** The report has carried the same note for weeks: *"Control arm thin — 4 out-of-band
question(s) in the last 10 episode(s) (40%) … gap_band is a prescription met, not a result."*
I had read that as "the arm is chronically short". Q1 (p=0.35, expected no, wrong): does one
control-bearing episode clear it? Yes, exactly. The window pattern, read off `mind/journal.jsonl`, is
`F T T F F F F F T T` = 4/10; appending one control-bearing record and dropping the oldest `F` gives
5/10 = 50%, which is `CONTROL_MIN_RATIO`, so `control_note()` returns `None`. Simulated forward, the
slide-out schedule is +1 → 50% (clear), +2 → 50%, +3 → 50%, +4 → 60%: three episodes sit on the
boundary, because the next three oldest entries in the window are also control-less. A 40% reading was
not a verdict on the gate; it was the position of the window.

Q2 (p=0.20, right): are those six control-less episodes ones the log-time gate knowingly allowed? No.
None of them carries a `thin` flag or a `date` field — they predate `--allow-thin` and
`CONTROL_WINDOW`. So the note compares the *gate's* post-hoc record against *pre-gate* history, which
is the failure mode `control_arm()`'s own docstring says the window was introduced to fix (2026-12-17:
all-time read 9/29 = 31% while the two post-gate episodes were 2/2). The window was halved, not
cleared.

Q3 (control, p=0.95, right): is the per-episode gate real? Yes — `bin/pi-mind:291-297` calls
`control_arm()` at log time and exits `refused: the control arm is …` unless `--allow-thin`;
`tests/pi-mind.sh:90-91` pins the escape hatch. The gate runs; only the note's denominator is stale.

**Creativity.** Problem: make a windowed metric report its own repair horizon, so "40%" reads as a
date instead of a verdict. Baseline: the note prints `ctl/eps (ratio%)` and nothing about which
entries will slide out. Eight variants, eight operators. Selected **exploit-unused-asset** (v6): the
journal's own ordering already holds the schedule — the note can print the pattern (`FTTFFFFFFFFTT`)
and the number of control-bearing episodes to reach the floor. Measured today by simulation against
the real log: horizon 1 episode to 50%, 4 to 60%, with three boundary episodes in between. Carried
alongside: **recombine** (v3), put the horizon next to the ratio in the same sentence, because the
numbers only mean something together.

Killed by measurement: `scale` (v7, widening the window to 30 makes the reading older, not truer —
it re-imports the pre-gate history this note already mis-reads) and `subtract` (v1, deleting the
ratio leaves only the per-episode gate, which is already silent when it passes and so cannot report a
thin week at all). Unbuilt and feasible: `invert` (v4, refuse to log any control-less episode —
`--allow-thin` exists precisely because some episodes cannot ask one) and `analogize` (v5, a
burn-in curve borrowed from control charts, which needs the same schedule arithmetic v6 already has).
