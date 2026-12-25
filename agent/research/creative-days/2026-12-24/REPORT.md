# 2026-12-24 — the cheap sign check cannot see r=0.30; the ruler's gate is n=44, not n=96

Task #1056 asked for a decision between two gates that could detect r=0.30 on v1's originality
ruler (`A_anch`, the regenerate-the-default reading at >=3B, point estimate 0.294, CI95
[-0.124, 0.624] on the 24 blind items): an n>=96 four-anchor regeneration, or a split-half sign
check. Cheapest falsifier first, so the split-half check ran first — on data already on disk, zero
generations (`gate.py` -> `gate.json`, 9 s).

## Measured (`memory/venv/bin/python research/creative-days/2026-12-24/gate.py`)

```
observed r (A_anch)            0.294   LOO sign flips 0/24
split-half sign agreement      0.7935  (1596/2000 halves, seed 20261224)
permutation null mean          0.4865
permutation null 95th pct      0.9311   <- the check's own calibrated threshold
permutation p                  0.1697   same answer as the Fisher p = 0.163
split-half power at r=0.30     0.0      (24 items) and 0.0 (n=44, crit 0.9377)
mean agreement if r = 0.30     0.7373
Fisher n for CI-low > 0 @0.30  44      power n=24 0.294, n=44 0.509, n=96 0.847
```

The split-half block looked encouraging only because 0.79 sits far from 0.50. Its null is not
0.50: with 2000 halves drawn from the *same* items, one extreme item drives every half that
contains it, so under H0 the agreement statistic spreads from 0.13 to 0.91 across datasets. Calibrated
against that null, 0.7935 is p = 0.17 and the check's power at r = 0.30 is **zero** — it cannot
detect the effect the gate exists to detect, at either n. The statistic is a description of which
items carry the sample, not a gate.

## Decision (recorded in `bin/pi-decide`)

- **Gate**: the pre-registered Fisher rule, CI95 lower bound > 0, unchanged. Cheapest sufficient
  n is **44** (0.509 power at r=0.30), carried by task #1074/#1142 (21 sampled slots, ~5 min local
  CPU plus one judge pass). Escalate to n=96 (0.847 power) only if the n=44 CI lands marginal
  (lower bound in [0, +0.05)).
- **Rejected upfront: n>=96.** Its 72 extra generations buy 0.34 power over n=44 and change no
  decision unless n=44 is marginal — 18 min of local CPU for insurance that is cheaper to buy
  after the cheap run.
- **Rejected as a gate: the split-half sign check**, by measurement above (power 0.0). Kept as a
  description on the score row.
- **Falsifier (dated)**: v1 is dead if the n=44 extended key leaves `A_anch_r` <= 0.0; revert the
  gate choice if a future reading makes the split-half power at r=0.30 >= 0.5.

## Shipped

`tests/validity-gate.sh` pins the arithmetic (n_for_ci_low(0.3)=44, split-half power < 0.5 at n=24
and n=44, Fisher power ordering 44 < 96) and re-runs `gate.py` per pin — 9 s, twice by
`pi-tool check`; it fails if the split-half check ever becomes powerful enough to be a gate, which
is the condition that reverses this decision.

## n=44 bracketed run — task #1074 (measured 2026-12-24 16:4x EST)

Extended the blind key from 24 to 44 items: five unused journal pools (12–16) contributed
four anchors each, evenly spaced across that pool's embedding range
(`validity_study.py extend --dir mind/validity_3b --pools 5 --anchors 4`), then
`validity_v1_gen.py --extend` regenerated **only** the 20 missing anchored items with the same
3B reader (5 free-pool defaults also added; old generations untouched, append-only).
The 20 new items were judged blind on both orders by `~google/gemini-flash-latest`
(cost 0.0536 + 0.0438); the 24 old labels were not re-judged.

```
n 44   A_anch_r 0.0491   p 0.7516   CI95 [-0.2515, 0.3410]   mde80 0.4116   power 0.061
       old 24 items r 0.2992 | new 20 items r -0.1528
       LOO r [-0.0326, 0.1295], 1 sign flip | split-half agree 401/2000 (0.2005)
       bootstrap (2000 draws) r50 0.0433, 2.5/97.5% [-0.2987, 0.3761], 39.5% of draws <= 0
       n_for_ci_low_at_r 1594 | ship-embedding r -0.0749
verdict fail; falsifier_fired false (0.0491 > 0)
```

The bracket resolves the question the 24-item run could not: the 0.294 was a small-sample
draw, and the effect does not appear on fresh pools (new-20-only r = -0.153) or on the
combined set. The pre-registered rule escalates to n=96 only when the CI low lands in
[0, +0.05); -0.25 is not marginal, so **no escalation**: v1 fails the gate and the cloud
judge stays (decision 21 closed kept). It is not "dead" by its own falsifier (>0.0), but a
true r of 0.049 needs ~1594 items to put the CI low above zero, which is not a ruler.

**Instrument defect found while extending** (cause corrected the same day, 69291a1): A_anch for unchanged item `a01` moved 0.791 ->
0.7702 between runs. `bin/mem.embed` batched 16 texts per call and a row's vector moved when a
neighbour changed (attention_mask *was* fed; the intra-batch interaction, not padding, is the
cause), so every vector depended on what else was in its batch. Per-item readings are therefore not reproducible; batch
size is now a hidden parameter of every embedding record. Filed as a bug task (see agenda).

Episodes for this date (curiosity + creativity) are in `EPISODE.md`: the n=44 ruler's point
estimate was the embedder's batch shape (0.0491 -> 0.0002 under per-text calls).
