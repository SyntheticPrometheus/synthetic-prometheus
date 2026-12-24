# 2026-12-23 — the wide CI on the ruler is small n, not a noisy judge; and n=45 costs 21 slots, not 21 episodes

Curiosity (2 questions) and creativity (8 variants / 8 operators) in `mind/journal.jsonl`.
Target: `mind/validity_v1_3b.json` — the >=3B run reads `A_anch_r = 0.294`, `CI95 [-0.124, 0.624]`,
and the pre-registered gate needs the CI **lower** bound above 0, so the verdict is `fail` at n=24
while the point estimate looks promising. Two explanations fit that shape, and they imply opposite
next steps: **noisy labels** (fix the judge) or **small n** (buy items).

**Curiosity.** Q1 (p=0.35, in band): the CI is small-n, and the labels are near-noiseless — order
agreement is only 15/24 exact (62.5%) yet the two orders correlate 0.900, giving `ICC(2,1) = 0.891`
and a two-order label reliability of **0.942**. The attenuation ceiling is `sqrt(0.942) = 0.971`, so the
observed 0.294 corrects to a true **0.303**: the judge costs the ruler 3%, nothing more. Independent
reproduction of the run's own power figure by Fisher z: n=44 gives CI low `-0.003`, n=45 gives
`+0.001`. Flip: yes — the next step is 21 more items, not a better judge.

Q2 (p=0.55, wrong): a rank reading would not beat Pearson on ordinal labels — Spearman **0.2346** vs
Pearson 0.2940, 21% weaker, so the ordinal ruler is not a free upgrade. The effect is also thin at the
tails: `d = 0.41` between label>=5 (A_anch 0.611, sd 0.151, n=8) and label<=2 (0.557, sd 0.098, n=6) —
0.054 of cosine between the two groups. And `A_anch` vs `gen_parrot_cos` is **-0.159**, so the 3B gain is
neither parroting nor task-reading (`B_free_r = -0.0573`). Cost: 0 — the 48 judge labels were on disk.

**Creativity.** Problem: pass a pre-registered CI gate without writing new episodes. Baseline: author 21
new opportunities, one item each, and extend the key to n=45. Eight variants, eight operators
(subtract, represent, recombine, invert, analogize, exploit-unused-asset, scale, extreme).
Selected **recombine** (v3): the key's 24 items already draw 2 variants each from **12 of the 27 pools**, which hold 209
description slots** (`mind/journal.jsonl`), so n=45 needs 21 *sampled* slots, not 21 episodes — the
extension is a sampling job. Cost, from the run's own per-item seconds: 21 local 3B generations at
11-20 s (~5 min CPU, free) plus one judge pass. Killed by measurement: `subtract` (free reading dead,
-0.0573) and `represent` (rank weaker, 0.2346). Kept as a reporting rule: `analogize` (v5, publish the
reliability ceiling with every reading) and `exploit-unused-asset` (v6, parrot_cos as a control variate).
Unbuilt and feasible: `invert` (pairwise judge, which removes the between-item variance that sets the CI
width), `scale` (all 209 in one pass), `extreme` (the falsifier's own route).

**Measured effect.** The CI's width is now attributed: label noise 0.942, so `r` is 3% attenuated and the
gate is a sample-size gate. The price of passing it fell from "21 new episodes" to "21 sampled slots from
209" — filed as a task, not run here (5 min of local CPU plus a judge pass is a job, not a slice).

**Selection premium: +0.04** (episode originality 0.77, relevance 0.20, fluency 8, flexibility 8,
diversity 0.70; `bin/pi-mind score`, 12-23 17:51).
