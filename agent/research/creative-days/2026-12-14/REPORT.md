# 2026-12-14 — episode: the band was never the thing the gate measured

Row `creative-daily` due 2026-12-14 17:33Z, worked in the dispatch session opened for it.
Journal rows: `mind/journal.jsonl` (curiosity + creativity, 2026-12-14).

## Curiosity (3 questions, 3 flips)

**Q1 (p=0.50) Does the 0.2–0.8 prior band buy decisions per minute over the rest of this
journal?** Yes on the arm that exists. 67 in-band priors: 48 flips, 0.72, 95.2 min, **0.504
flips/min**. 7 out-of-band priors (all high, none low): **0 flips, 0.000/min**, 2.1 min. E1's
own protocol ("flip_rate and evoi_per_cost, band vs out-of-band") is answerable on 22 episodes
of log, and the answer is a wide separation — but it is only one side of a control: no question
has ever been asked below p=0.2, so the low arm is empty and the contrast is band-vs-high only.

**Q2 (p=0.60) Is the failing calibration verdict a property of the priors, or of the target they
are graded against?** The target. `skills/curiosity` defines the prior as "your probability the
answer is already knowable from here", but `quality()` scores it against `changed`, which the
same skill defines as "the answer changed an action, a design, or a reported claim". Those are
different constructs: a lookup you never did can flip an action, and an answer you could already
derive cannot. The test fixture proves the mismatch — `tests/pi-mind.sh` builds 5 questions at
p=0.9 with no flip and 5 at p=0.1 that flip and asserts this must `fail` as "priors that point
the wrong way", when under the skill's own definition that journal is *perfectly calibrated*.
So `bss -0.42 / auc 0.34` measures prior-vs-impact and says nothing about whether the priors
predict knowability. Same failure class as INC-65: a number gating a claim measured a different
thing.

**Q3 (p=0.70) Is a construct-correct target available without a new field?** No. `source` is
free text (`api`, `rg`, `tests/pi-swarm.sh piped to head`, `instrument.py`, `temp-dir run`,
`bin/pi-mind:27`), so classifying lookup-vs-measurement would be a hand-rolled guess dressed as
a label; the honest alternatives are to record a knowability outcome at ask time or to read the
band on its arm contrast. changed: the classifier was not built.

## Creativity — problem and default

Problem: `bin/pi-mind reliability` blocks `gap_band` with a calibration fail computed against the
wrong target, so the band cannot be trended for a reason that is not about the band.

Default (the careful engineer): **add a `knowable` boolean to every question, backfill the 74
existing priors by re-reading each source, and recompute Brier/AUC against it.**

Hard: the live journal keeps resolving; `tests/pi-mind.sh` stays green; past journal rows are
not rewritten; the research loop's falsifier keeps a runnable number. Soft: the printed verdict
stays one line.

Eight variants, six operators, screened before ranking:

- v1 subtract — print the in-band vs out-of-band `flip_rate` and `flips/min` contrast, which
  needs no per-item probability, and label the Brier as prior~impact. **Feasible, selected.**
- v2 relocate — move the outcome into the resolver: classify `source` at read time as
  lookup vs measurement and calibrate against that. **Killed:** free-text sources make the class
  a guess (Q3), and a guessed label is the defect being fixed.
- v3 invert — stop asking for a probability; ask for the falsifying observation ("what would I
  see if this is already known") and score whether it was recorded. **Killed:** every future
  question changes shape and 74 past ones have no such field; a migration, not a fix.
- v4 compose — make the band a structural constraint at log time: refuse a log whose questions
  are all in-band or all out, so the control arm always exists. Feasible, unshipped: it fixes
  future journals and nothing about the current verdict.
- v5 exaggerate — pre-register the expected answer form (yes/no, number, path) and grade the
  prior by form match, a categorical target with no Brier. Feasible, unshipped: a taxonomy to
  defend plus 74 unlabelled rows.
- v6 represent — record the target beside the prior (`prior_of: knowable|flip`), absent = legacy,
  and group the score by declared target so a mismatch is visible instead of silently penalised.
  Feasible, folded into v1 as the label on the report line; not a gate.
- v7 analogize — a question is a bet: stake one stated next action and score whether that action
  changed. Feasible, unshipped: `changed` is already written in hindsight, so the bet is
  reconstructed after the answer.
- v8 subtract-nothing — delete Brier/AUC from the gate entirely and keep only arm contrast.
  **Killed:** the research loop's falsifier names Brier skill > 0, so removing it removes the
  falsifier rather than fixing it.

Selected v1+v6-lite. Shipped in `bin/pi-mind` (`quality()` computes `arm_in`, `arm_out`,
`arm_verdict`; `print_quality` and the REPORT section name the target). Verified:
`sh tests/pi-mind.sh` 43 checks, rc 0, byte-identical across two runs; live
`bin/pi-mind reliability` now prints `E1 arms in n=67 flip=0.72 0.504/min; out n=7 flip=0.00
0.000/min measurable`.

Residual: the gate itself still grades the prior against `changed`; correcting the construct
(a recorded knowability outcome, or dropping the per-prior gate in favour of the arm contrast)
is a decision that changes the research loop's falsifier, filed as a task rather than taken
inside a daily episode.
