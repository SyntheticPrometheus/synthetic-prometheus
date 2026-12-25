# 2026-12-24 (episode) — the ruler's point estimate was the embedder's batch shape

Curiosity (2 questions) and creativity (8 variants / 8 operators) recorded in `mind/journal.jsonl`.
Target: `mind/validity_v1_3b.json`, whose n=44 verdict reads `A_anch_r = 0.0491`, `p = 0.752`,
`CI95 [-0.2515, 0.3410]` under the `fail` verdict that `tasks #1056/#1074` closed this afternoon. The
same day, task #1155 found that `mem.embed` batched 16 texts per inference call and that a row's
vector moved by up to 0.27 when a *neighbour* changed; 69291a1 made it one call per text. So one
number in that verdict was produced by an instrument that no longer exists.

**Curiosity.** Q1 (p=0.30, in band): is the batch dependence material? Yes, and it was the whole
effect — `memory/venv/bin/python mind/validity_v1.py score --dir mind/validity_3b`, 4.4 s, zero
tokens, 176 texts:

```
old (batch-16)  A_anch_r 0.0491  p 0.752  CI95 [-0.2515, 0.3410]  n_for_ci_low_at_r   1594
new (per-text)  A_anch_r 0.0002  p 0.999  CI95 [-0.2967, 0.2971]  n_for_ci_low_at_r 96040001
same 44 labels, same generations; old per-item reading kept at mind/validity_3b/per_item.batch16.json
```

The verdict is `fail` either way, but the only positive number in it was an artifact: at 0.0002 the
falsifier (`A_anch_r <= 0.0`) is 0.0002 short instead of 0.049 short. Flip: yes — the earlier report's
"instrument defect" sentence is now the headline of the reading, not a footnote, and 0.049 must not
be quoted again.

Q2 (p=0.60, wrong): is the movement concentrated in a few items, so an outlier band would catch it?
No — diffuse. Mean `|delta A_anch|` 0.0165 across 44 items, largest `a03` 0.587 -> 0.660 (0.074), only
2 of 44 above 0.05, top three hold 22% of the total. Stability went with it: LOO sign flips 1 -> 27 of
44, split-half agreement 401 -> 129 of 2000 (0.065, against a 0.4865 null mean), so `A_anch` now reads
as independent of its label at any n rather than marginal. Flip: yes — no per-item band would have
caught this; only re-derivation does.

**Creativity.** Problem: make a reading comparable to the last one when the embedder is itself the
variable. Baseline: trust `EMB_MODEL -b1` on the embedding row and re-run the score whenever something
looks off. Eight variants, eight operators (subtract, represent, recombine, invert, analogize,
exploit-unused-asset, scale, extreme). Selected **exploit-unused-asset** (v6): `tests/mem-embed.sh`
already pins that one text gives one vector, so `cmd_score` now asserts it *before* writing a verdict —
`instrument_ok()` embeds a probe alone and alongside a long neighbour and refuses the reading below
cos 0.9999. Shipped in `mind/validity_v1.py`; measured `cos(alone, batched) = 1.000000` and the two
reruns agreed bit for bit (`A_anch_r 0.0002` twice). It is the only variant that would have caught
today's defect at read time, and it costs ~1 s.

Killed by measurement: `represent` (v2, a ceiling multiplies 0.0002 by 1.03 — no information) and
`subtract` (v1, the point estimate is exactly what the falsifier reads, so deleting it hides the
number that decides). Kept as a reporting rule: `recombine` (v3, hash the vector matrix into the
verdict so two verdicts can be diffed instead of argued about). Unbuilt and feasible: `invert` (v4,
paired difference against the shipped ruler), `analogize` (v5, recalibration record across instruments),
`scale` (v7, all 209 slots), `extreme` (v8, moving the falsifier to 0.001 after seeing 0.0002 — the
move the pre-registration exists to forbid).

**Selection premium: +0.03** (episode originality 0.67, relevance residual -0.06, fluency 7.76,
flexibility 7.72, diversity 0.71, pool rate 1.00; `bin/pi-mind score`, 12-24 17:47).
