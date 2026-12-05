# 2026-12-02 — episode 10: E1 had no control arm, and gap_band=1.00 hid it

Row `creative-daily` due 2026-12-02T22:33Z, session started 22:41Z (8 min late).
Journal rows: `mind/journal.jsonl` (curiosity ts 1796251451, creativity ts 1796251465).

## Curiosity (3 questions, 2 flips)

**Q1 (p=0.4) Does the journal hold an out-of-band prior that could serve as E1's control arm?**
No. 40 questions across 10 curiosity rows, priors 0.25–0.70, all inside 0.2–0.8: `gap_band` is
1.00 in all 10 episodes and `controls` was 0. E1's metric is "flip_rate, band vs out-of-band",
so the comparison has never had a second arm, and a metric at 1.00 read as a target met.
Within-band flip rate by prior tercile: 0.58 (0.2–0.45, n=12), 0.83 (0.45–0.60, n=18),
0.60 (0.60–0.80, n=10) — non-monotonic, so the band is not even internally ordered.
Flipped: today's problem is the missing control, not the band.

**Q2 (p=0.6) Is the 2026-12-01 v6 selection shipped?**
No. `--implemented` is a bare `store_true` (`bin/pi-mind:607`) with no check behind it, and the
two most recent creativity rows carry `implemented: false` (v3 → #644, v6 → nothing). Flipped:
filed **#709** so the refusal is a task with a repro rather than a sentence in a report.

**Q3 (p=0.5) Is the ≈0 selection premium a few null premiums or every pick at the pool mean?**
Every pick. Nine premiums: −0.004 −0.107 +0.201 −0.087 +0.061 −0.024 −0.059 −0.033 +0.031,
3/9 positive, mean −0.002, and no row had an unresolvable selection. Not flipped (p=0.5, answer
was the boring one): the near-zero mean is a real spread around the pool mean, not a bug.

## Creativity — problem

E1 cannot be tested: the logging habit produces no out-of-band question, so the control arm the
experiment's own metric names is empty, and nothing in the report says so.

Default (baseline): keep logging inside 0.2–0.8 as the skill prescribes, and at 20 episodes
compare the band's flip rate with whatever out-of-band questions happen to exist by then.

Eight variants, eight operators, feasibility screened first (hard constraints: journal-only, no
new store, a check runnable from the repo, no weakening of the day-key guard):

- v1 subtract — delete the band rule, score only flips-per-minute; the band claim dies without
  evidence. Feasible, not tried.
- v2 invert — an in-band question must name the two facts that would move its prior 0.2 each way;
  an out-of-band question needs none, so controls become the cheap path. Feasible, not tried.
- v3 recombine — clinical-trial randomisation ratio: one deliberate control question per episode,
  tagged as the control arm. Feasible, not tried.
- v4 scale — one all-out-of-band episode per week (3 near-certain, 3 near-ignorant).
  **Killed**: its check needs four weeks, outside this cycle.
- v5 analogize — treat 40/40 as class imbalance and report a weighted flip estimate, the way a
  spam filter corrects a 99/1 label ratio. Feasible, not tried.
- v6 represent — report the absent arm as a first-class count beside `gap_band`. Tried, kept.
- v7 extreme — every question at p=0.5 to find the flip ceiling. **Killed**: 0.5 is inside the
  band, so it builds no control arm.
- v8 exploit-unused-asset — an independent reader reclassifies the 40 existing rows against their
  cited sources; the existing journal becomes the control. Feasible, not tried.

Selected **v6**, premium **+0.246** above the pool mean (originality 0.573, relevance residual
+0.053, diversity 0.687, feasibility 0.75, tried 1, hit 1). It is the smallest change that makes
the defect impossible to miss on the next read, and its check runs today.

## Shipped

`bin/pi-mind`: `metrics_curiosity` now returns `controls` (out-of-band prior count), the score
table prints it beside `gap_band`, `aggregate` sums it per arm rather than averaging, and both
`pi-mind score` and `pi-mind report` print:

    0 out-of-band question(s) in 11 episode(s): E1's band-vs-out-of-band comparison has no
    control arm, so gap_band=1.00 is a prescription met, not a result

`tests/pi-mind.sh` §2c pins it both ways (0 controls → note present; one 0.9 prior → controls=1,
note gone); `sh tests/pi-mind.sh` passes 20/20 checks.

## Residual unknowns

- The control arm is still empty: v6 made the absence visible, not the arm. Whichever of
  v3/v5/v8 is picked next is the first episode that can move E1's metric.
- #709 is the unshipped 12-01 selection; the class it names (a row claiming `implemented` with no
  link) is the same as #504.
- Guard: day-key check read "work" before logging and "episode already logged for 2026-12-02"
  (exit 1) after — verified this session.
