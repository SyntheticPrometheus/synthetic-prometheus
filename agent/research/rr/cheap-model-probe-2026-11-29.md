# Cheaper-model probe, measured 2026-11-29

Method: `pi -p --no-session --model M --mode json` on 5 objective tasks (tool read+count,
file rewrite from a buggy function checked by asserts, one-word instruction, read-compute-write-json,
anti-hallucination check against a function that does not exist). 3 reps on the last two tasks.

Result: 4 models x 5 tasks = 20 runs, 20/20 correct. No quality separation at this size (ceiling).

Measured cost per run over the shared subset (6 runs each, D+E):
  qwen/qwen3.7-flash              $0.000126
  deepseek/deepseek-v4.1-flash-1017 (current default) $0.000144
  deepseek/deepseek-v4.1-flash    $0.000239

Projected per-turn at list prices:
  warm turn (in300 / cacheRead18k / out300): v4.1-flash 0.28x, qwen3.7 0.46x, glm-5.3-flash 1.69x of current
  heavy turn (in5k / cacheRead50k / out4k):  v4.1-flash 0.42x, qwen3.7 0.36x, glm-5.3-flash 0.75x

Finding: cacheRead price (current: $0.01/M) dominates agent turns, not output price.
glm-5.3-flash has the cheapest output ($0.0815/M) and is the most expensive on warm turns
because its cacheRead is $0.03/M. deepseek-v4.1-flash's cacheRead is $0.001014/M (10x cheaper
than the current default).

Open: same-quality evidence on hard work needs the pinned suite with k repeats + judge, not n=1 probes.

## Measured on the pinned suite, 2026-12-02 (task #597): not a cost win

`selfimprove/modelgate.py` over two k=3 runs of the 22-task suite (66 results each), same judge,
arm and policy, differing only in the model:

```
base  deepseek/deepseek-v4.1-flash-1017  62/66  $0.1786  out 202052   (current default)
cand  deepseek/deepseek-v4.1-flash       65/66  $0.3997  out 293973
  accounting-sum 2/3 -> 3/3, audit-mix-2 2/3 -> 3/3, long-reports 2/3 -> 3/3
cost delta +123.7%
```

Verdict HOLD: the candidate gained 3 passes but cost 2.2x more, so the per-run price advantage in
the probe does not survive real turns — it emitted 294k output tokens against 202k and hit the
per-task cost limit on 4 tasks vs 1. settings.json untouched (`defaultModel` stays flash-1017).

Runs: `selfimprove/runs/20261201T162607-base` (base), `selfimprove/runs/20261202T052116-base`
(cand), jobs j75870717 and j26249094. The gate's HOLD line now names a candidate that gains passes
as a capability gain rather than calling the pass counts equal; `selftest_modelgate.py` 10/10.

Measured below on the pinned suite: qwen/qwen3.7-flash (task #710).

## Measured on the pinned suite, 2026-12-17: qwen/qwen3.7-flash

Candidate `qwen/qwen3.7-flash` through `selfimprove/modelgate.py` against `selfimprove/runs/20261210T182217-base/result.json`
(full 25-task suite, k=3 = 75 results, same judge/arm/policy):

```
base openrouter|deepseek/deepseek-v4.1-flash-1017|  73/75  $0.2164  out 254161
cand openrouter|qwen/qwen3.7-flash|  57/75  $0.2914  out 352131
  audit-mix            base 3/3  cand 0/3
  audit-mix-2          base 3/3  cand 0/3
  impact-audit         base 2/3  cand 0/3
  long-reports         base 2/3  cand 3/3
  release-brief        base 3/3  cand 1/3
  spec-10              base 3/3  cand 1/3
  stale-cache          base 3/3  cand 0/3
  upgrade-brief        base 3/3  cand 1/3
cost delta +34.6% (suite totals, same judge and arm)
REJECT: hard break on audit-mix, audit-mix-2, stale-cache — base passed every rep, cand none
```

Run: `selfimprove/runs/20261217T062039-base/result.json`. Task #710.

