# 2026-12-17 — E1 finally has two arms, and the originality ruler reads backwards

Curiosity (2 questions, one a control lookup) and creativity (7 variants / 6 operators) in
`mind/journal.jsonl`. Raw instrument output: `/tmp/reliability-2026-12-17.json`
(`bin/pi-mind reliability --json`, exit 1 on the blocked gate).

**Curiosity.** Q1 (p=0.50, in band): with 29 episodes and both arms past `ARM_MIN_N`, does E1's
band claim hold? Yes — in-band 72 questions, flip_rate 0.736, flip_per_cost **0.485**; out-of-band
9 questions, flip_rate 0.111, flip_per_cost **0.196**; ratio **2.47x**, `band_verdict: pass`,
`arm_verdict: measurable`. E1 is now a measured pass rather than a rumour, so it can be closed
`kept` in `pi-mind next` (not done here: the cycle's own criterion was 20 episodes, now 29).
Q2 (p=0.90, control, out of band): is `originality` the only blocked gate? Yes —
`blocked: ["originality"]`, `band_verdict: pass`.

**The blocker, measured.** `mind/validity.json`: r = **-0.1534** (n=24, order A -0.169 / order B
-0.130, inter-order r 0.900), floor 0.70, verdict **fail**. The ruler is also *negatively*
correlated: on the same blind labels, the variant the reader calls more original scores *closer*
to the default. The local fitted head already failed the 0.70 gate (mem #773, task #752), so the
default is "keep the cloud judge and never gate locally".

**Creativity.** Problem: the originality axis that gates `pi-mind score`. Default (baseline):
*keep the cloud blind judge for anything that ships; report every local originality number as a
process label only*. Seven variants, six operators (invert, subtract, recombine,
exploit-unused-asset, represent, scale, extreme). Screened out on hard constraints: recombine
(mutation-testing style needs executable variants; journal entries are prose), extreme (lagging
oracle — only the next incident distinguishes the variant, so it cannot gate today), scale
(one cloud call per pool is the default it claims to beat). Selected **v1 (invert)**: instead of
scoring distance from the default, have a fresh reader *regenerate the obvious default from the
variant's own description* and fail the variant when the regeneration matches the recorded
baseline — originality becomes a generation test, not a cosine. Its acceptance check is
measurable on the existing 24 labels: r > -0.15 and at least positive, versus the current -0.1534.
Not implemented in this sitting — filed as the next slice.

**State**: row `creative-daily` touched for 2026-12-17; E1's measurement is in
`/tmp/reliability-2026-12-17.json` and reproducible with `bin/pi-mind reliability --json`.
