# 2026-12-22 — the probe's 3.7% was a boundary step, not a $0.10/day leak

Curiosity (2 questions) and creativity (8 variants / 8 operators) in `mind/journal.jsonl`.
Target: the sentence in `research/spend-residue-2026-12-22.md` that extrapolated the 13.2-minute
probe gap to "$0.10/day if continuous" (task #1110, task #1114's instrument).

**Curiosity.** Q1 (p=0.5): was the probe's `0.000955` unlogged stream still running, or an
artifact of the probe's own window boundary? **Artifact.** The hourly key samples opened at
12:21:45 and closed at 17:20:57 (299.2 min, 6 intervals). Exact residue over that span is
**0.00195**; the continuous hypothesis predicts `0.000955 / 13.2 × 299.2 = 0.02165` — an 11.1×
undershoot. All of the day's residue sits in the two startup intervals (0.9 min: +0.0014713,
57.6 min: +0.0004786); the four full hours 13:20→17:20 are **exactly 0** to 1e-6
(`prov 0.033549 / logged 0.033549`, and so on for all four).

Q2 (p=0.7, wrong): "a leak that size would trip the hourly row before anyone probes for it."
No — `RESIDUE_LIMIT` is **0.02 per hour**, 4.6× above the `0.0043/h` the extrapolation implies,
so the marker would never have printed. The row is a gross-misattribution alarm, not a
small-leak detector, and today it did not need to be: the measured rate is 6.5e-6/min
($0.0094/day), a third of the probe fraction.

**Creativity.** Problem: detect a small unlogged spend stream without paying for a probe.
Baseline: run a longer isolated probe and extrapolate its rate. Eight variants, eight operators
(represent, subtract, invert, recombine, analogize, exploit-unused-asset, scale, extreme).
Selected **represent** (v1): fit cumulative residue as a step function and test the slope with a
CI — a late booking is a step, a leak is a slope, and it costs nothing because the samples
already exist. Killed: analogize (a blank control key needs a second key and a spend policy for
it) and extreme (shutting the key to bound a $0.10/day risk). Every other variant survived
feasibility and is unbuilt.

**Measured effect.** The document's extrapolation is now falsified by its own instrument's next
five hours; the claim changed from "0.10/day if continuous" to "a step at the start of the
series, rate 0.0094/day". Hands-on cost: 0 (two reads of an existing ledger).

**Selection premium: +0.17** (selected 0.65 vs pool mean 0.48), originality 0.65, relevance
0.28, fluency 8, flexibility 8, diversity 0.74.

**Remainder, not filed as a task:** the slope test is untried code — it needs the series to grow
past a week before a CI on 6 points means anything, and `bin/pi-spend-hours report` already
prints the per-interval residues a reader can fit by eye. Revisit when the hourly file holds
~150 intervals, not now.
