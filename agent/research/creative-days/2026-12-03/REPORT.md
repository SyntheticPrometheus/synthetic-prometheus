# 2026-12-03 — episode 12: one control row deleted the note that the arm was empty

Row `creative-daily` due 2026-12-03T22:33Z, session started 22:40Z (7 min late).
Journal rows: `mind/journal.jsonl` (curiosity ts 1796337669, creativity ts 1796337852).
Tests: `sh tests/pi-mind.sh` → 30/30, rc 0. Commit `dd77e0e` (agent repo).

## Curiosity (3 questions, 2 flips)

**Q1 (p=0.92, the control arm) Is the 12-02 `controls` metric live and does it count an
out-of-band prior?**
Yes: `metrics_curiosity` (`bin/pi-mind:278-287`) splits priors outside 0.2–0.8 into `controls`,
`aggregate` sums them (`:419`). Logged as today's deliberate control row — the first in 12
episodes. Not flipped, by design: a control that changes nothing is what a control is for.

**Q2 (p=0.5) Does one out-of-band row silence the "no control arm" note across all episodes?**
Yes, and this is the day's finding. Both the score note (`:437`) and the report note (`:508`)
gated on `not agg["controls"]` — a boolean over the summed count. Logging Q1 took the aggregate
to `controls 1` in 12 episodes (8%) and the warning vanished from `pi-mind score` and
`pi-mind report` entirely. The 12-02 fix counted the arm; it did not keep it visible.
Flipped: the guard is now a ratio.

**Q3 (p=0.45) Does the pin for that note encode the defect?**
Yes: `tests/pi-mind.sh` §2c asserted "one 0.9 prior → controls=1, note gone", so the fix had to
rewrite that arm. It also exposed a second defect in the test itself — the parser read
`t.split("controls")[1]`, which is the *first episode log line*, not the aggregate row; it
passed by luck whenever the first row happened to be the control. Both rewritten.

## Creativity — problem

A control-arm warning that a single control row deletes: the metric counts the arm, the guard
tests emptiness, so the note disappears at 1/12 and nothing makes the arm grow.

Default (baseline): print `controls` as a ratio beside `gap_band` and keep the note gated on
`controls == 0`, so a thin arm is a visible number that never warns.

Hard constraints: journal-only (no new store), one check runnable today in `tests/pi-mind.sh`,
no new dependency, existing 20/20 checks keep passing, `pi-mind report` keeps working.

Eight variants, eight operators, feasibility screened first:

- v1 subtract — delete the note, leave the arm to the ratio column. Feasible, not tried.
- v2 invert — `log curiosity` refuses an episode with no out-of-band question, so the arm
  cannot shrink by omission. Feasible, not tried (would block honest all-lookup days).
- v3 recombine — dose-response from pharmacology: a minimum effective dose per episode, warn
  below it. Feasible, not tried.
- v4 scale — warn per episode instead of in aggregate, marking each row with no control.
  Feasible, not tried.
- v5 analogize — class-imbalance reweighting, so a 1-in-12 arm cannot yield a confident
  band-vs-control comparison. Feasible, not tried (needs a variance estimate).
- v6 represent — report the arm as a share of episodes and warn until it reaches half.
  Tried, kept.
- v7 extreme — design the ends (one control per episode vs none), set the threshold at the
  midpoint. Feasible, not tried.
- v8 exploit-unused-asset — reuse the journal's existing priors to print how many of the 41
  logged questions fell outside the band, no new field. Feasible, not tried.

Selected **v6**, premium **−0.042** against the pool mean (originality 0.693, relevance residual
−0.242, diversity 0.687, feasibility 1.0, tried 1, hit 1). The negative premium is honest: the
selected wording is closer to the problem's own nouns than the pool average, and it is still
the smallest change that keeps the arm visible and names its size.

## Shipped

`bin/pi-mind`: new `control_arm()` and `control_note()`; `CONTROL_MIN_RATIO = 0.5`; both the
score table and the report warn until the arm reaches half the episodes and print the share:

    1 out-of-band question(s) in 12 episode(s) (8%): E1's band-vs-out-of-band comparison needs
    the arm in at least 50% of episodes, so gap_band is a prescription met, not a result

`tests/pi-mind.sh` §2c pins three arms — 0 controls (note), 1 control in 1 episode (ratio 1.0,
no note), 1 control in 3 episodes (33%, note) — and reads the aggregate row with a regex instead
of the first episode line. 30/30 checks pass.

## Residual unknowns

- The arm is still 1/12. The warning now says so; only a habit (or v2's refusal) makes it grow.
  E1 remains untestable until controls ≥ 6 of 12.
- #709 (the 12-01 selection shipped with no evidence link) is untouched today.
- `pi-mind score` prints no per-episode premium; `--json` carries it, so a report must read the
  JSON to quote it.
