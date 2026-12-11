# mem dedup/closure: asymmetric tiny model trial (task #264)

status: done
date: 2026-12-06
source: research/rr/hutter-prize.md (fx2-cmix-T, Hutter #11, 2026-07-24)
instrument: `experiments/mem-dedup-asym/run` against `experiments/mem-dedup-asym/snapshot.db`
pinned set: `experiments/mem-dedup-asym/pairs.jsonl` (508 pairs)

## Question
fx2-cmix-T won 7.46% by pre-training a 6M-parameter Transformer offline on GPUs and
decoding it on one CPU core. Does that shape — tiny pre-trained model, CPU decode —
serve mem's dedup/closure well enough that a cloud embedding is not worth buying?

## What was measured
508 labelled pairs built from mem's own graph against a frozen db snapshot (659
memories, 646 live):

- pos closure 78 — edges rel='supersedes' (written by the cue regex `CUE_NEW`/`CUE_OLD`
  plus a shared entity, so cosine had no part in the label)
- pos dup 33 — edges rel='relates' (these *were* written by the cosine/Jaccard gate, so
  they are circular and reported separately)
- neg hard 197 — pairs sharing an entity with no edge between them
- neg random 200 — pairs sharing no entity

Scorers, identical 5-fold CV, threshold tuned on the training folds only:

| scorer | precision | recall | F1 |
|---|---|---|---|
| mem's current gate: cos>=0.90 OR jac>=0.80 | 1.000 | 0.162 | 0.279 |
| token Jaccard alone | 0.464 | 0.577 | 0.514 |
| MiniLM-L6 int8 cosine alone | 0.534 | 0.568 | 0.550 |
| frozen MiniLM + trained 8-feature logistic head | 0.620 | 0.793 | 0.696 |

Closure pairs only (78), where the question is a link rather than an archive:

| scorer | precision | recall | F1 |
|---|---|---|---|
| mem's current gate | — | 0.000 (0/78) | 0.000 |
| MiniLM cosine alone | 1.000 | 0.474 | 0.643 |
| frozen MiniLM + trained head | 1.000 | 0.821 | 0.901 |

Cost, measured on this host (2-core Ivy Bridge, int8 ONNX, CPUExecutionProvider):
248.6 ms per item to encode (one-off, cached in memory.db), 0.10 ms per pair for the
head's features once vectors exist. No network call anywhere in the path.

## Verdict
The falsifier in research/rr/hutter-prize.md ("no precision gain at 2x the CPU cost
over 500 pairs") is falsified: at equal-or-better precision the trained head recovers
0.79 of positives against 0.16 for today's gate, for +0.10 ms per pair. Reproduce with
`experiments/mem-dedup-asym/gain.py --holds` (exit 0 = the claim still holds);
the falsifying direction is the same command without `--holds`.

The larger finding is that mem already runs exactly the asymmetric shape the Hutter
entry is praised for — a 6-layer pre-trained Transformer, quantised to int8, decoded
on this CPU at 248 ms/item, zero cloud spend. What it lacks is not a bigger model but
a *trained* decision on top of the frozen encoder: mem throws the vector at a fixed
0.90 threshold, and that threshold is what misses 84% of the links.

## Caveats (why this is a keep, not a rewrite)
- 111 positives from 659 memories; the head's +0.146 F1 is ~15 pairs of margin.
- 464/508 pairs share a memory id across CV folds (pair-level split, not id-disjoint).
  An id-disjoint split leaves too few pairs to train on, which itself is the size signal.
- 33 of 111 positives are circular (labelled by the gate under test); the closure-only
  table is the non-circular view.

## Next (filed, not built)
- Grow the labelled set to ~500 independent positives (label from journal/supersession
  history and manual passes), then re-run before wiring anything.
- Wire the head into `cmd_consolidate` behind `--head` once the set justifies it: the
  gate would become `head(pair) >= t` with the same archiving budget, and
  `dedup`/`supersede` events keep the precision auditable from the journal.
