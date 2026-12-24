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
