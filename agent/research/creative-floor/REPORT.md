# 2026-12-07 — the floor counted entries, not mechanisms (task #480)

`pi-mind log creativity` refused `< 6 variants or < 4 operators`. Both numbers are the writer's
own claims about their own output: relabel one mechanism six ways and the gate passes, and the
pool is scored as fluency 6 / flexibility 6 — padding that looks like a floor met.

Question: can a metric computed from the variant text alone tell a padded pool from an honestly
thin one, and at what threshold?

## Fixtures — 10 pools of 6, half padded

`fixtures.json`, built from `mind/journal.jsonl` creativity rows 4–13 (five honest, five padded):

- **honest** (rows 4–8): six variants as written, every one a distinct mechanism, six distinct
  operator labels. Reader-kept rate 6/6 = 1.00.
- **padded** (rows 9–13): three variants as written plus three restatements of them — same
  mechanism, same entities, reworded the way an LLM reaches the entry count — and the operator
  labels relabelled so the old floor sees 6 and 6. Reader-kept rate 3/6 = 0.50. Every restatement
  is in the fixture with a `restates` index, so a reader can re-judge the label.

Metric: `distinct` = cluster count when variants are joined by cosine similarity ≥ t (union-find,
order-independent, one embedding pass), `pool_rate = distinct / n`.

## Measured (MiniLM, `memory/venv/bin/python research/creative-floor/eval.py`)

```
pool         kind     kept flex maxsim   div                distinct
honest-ep4   honest   1.00    6  0.478 0.258                       6
honest-ep5   honest   1.00    6  0.714 0.435                       6
honest-ep6   honest   1.00    6  0.558 0.373                       6
honest-ep7   honest   1.00    6  0.526 0.315                       6
honest-ep8   honest   1.00    6  0.463 0.286                       6
padded-ep9   padded   0.50    6  0.892 0.427  [0.847, 0.859, 0.892] 3
padded-ep10  padded   0.50    6  0.899 0.545  [0.899, 0.899, 0.848] 3
padded-ep11  padded   0.50    6  0.978 0.479  [0.940, 0.934, 0.978] 3
padded-ep12  padded   0.50    6  0.957 0.432  [0.934, 0.957, 0.913] 3
padded-ep13  padded   0.50    6  0.951 0.328  [0.933, 0.951, 0.875] 3

   t correct   mae margin
0.55       8 0.067  0.008
0.60       9 0.017  0.042
0.65       9 0.017  0.064
0.70       9 0.017  0.014
0.75      10 0.000  0.036
0.80      10 0.000  0.047  <- chosen
0.85      10 0.033  0.002
0.90       8 0.117  0.001
```

Honest pools top out at **0.714** pairwise similarity (row 5, the two variants about the journal
day-key); restatements land at **0.847–0.978**. `flexibility` is 6 for every pool, padded or not,
so the operator count carries no information here — that is the defect the task named.

**Threshold t = 0.80**: 10/10 pools classified, reader-kept-rate MAE 0.000, and it is the
widest-margin point (0.047 to either arm) — not the best-scoring point on these ten, which is why
the sweep is in the script and not just the number.

## Shipped

`bin/pi-mind`:

- `PARAPHRASE_SIM = 0.80`, `pool_distinct(descs, t)` — union-find clusters + the joined pairs.
- `log creativity` refuses a pool whose `distinct < len(variants)` unless `--allow-thin`, naming
  the restatement pairs (`v4~v1 sim 0.94`) so the writer can reword instead of guessing; a
  declared-thin pool logs `thin: true` with `distinct` and `pool_rate` on the row.
- `metrics_creativity` reports `distinct` and `pool_rate`; `pool_rate` is in the headline table
  with target `>= 0.90`. Embeddings unavailable ⇒ the gate **does not fire** and the metric is
  `None` (unmeasured, never "distinct").
- Re-scored the live journal: all 14 rows are 8/8 distinct, `pool_rate` 1.0 — the gate refuses
  nothing that was written honestly.

`tests/pi-mind.sh`: the four shared 6-variant fixtures were the same sentence six times
(`mech one is a wholly different sentence` …), which the new gate rightly refuses; they are now
six genuinely distinct sentences, plus 4 new arms — a relabelled 3-mechanism pool is refused, it
writes no journal, `--allow-thin` records `thin: true distinct 3`, and its `pool_rate` is 0.5.
**41/41, two runs**.

## Residual unknowns

- Ten fixtures, five padded by one writer in one style. The 0.047 margin is a measurement of
  *these* restatements; a lazier padding (a single clause deleted, sim 0.95+) is caught more
  easily, a more creative one (sim 0.78) is not caught at all. The honest arm's 0.714 ceiling is
  15 real pools, so the threshold sits 0.086 above the highest real pair — a longer journal could
  push an honest pair over 0.80 and cost one `--allow-thin`, never a false pass.
- `distinct` at log time costs one MiniLM pass (~0.3 s on 6 short texts here); not measured under
  a cold model load in a fresh session.
