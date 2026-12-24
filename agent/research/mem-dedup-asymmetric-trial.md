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

## Grown set + `mem consolidate --head` (agenda task #764, 2026-12-17)

Task #264's set leaked: 464/508 pairs shared a memory id across CV folds, so the
head's 0.696 F1 was optimistic. The set was rebuilt against the LIVE db
(`experiments/mem-dedup-asym/snapshot2.db`, 761 live memories, 774 embeddings):

- **closure-cue 237** — entity-sharing, same-kind, non-pinned pairs that satisfy the
  cue rule (CUE_NEW in the newer body AND CUE_OLD in the older, or jaccard>0.5) with
  **no cosine test at all**, so the label is independent of the encoder
- **closure-edge 33** — pairs mem already wrote as `rel='supersedes'` (mildly circular: the cue ran under cos>=0.72)
- **dup-circular 15** — `rel='relates'`, written by the cosine gate; reported, never used for the verdict
- **neg-hard 299 / neg-random 300**

884 pairs, **285 positives** (up from 111). ~500 is unreachable at this corpus size:
744 live memories carry 34 supersedes edges and 237 cue-satisfying pairs; a corpus
with ~5x the supersession structure is what would produce 500 independent positives.

CV is now leak-free: a memory id is hashed to one fold and a pair is scored only when
both ids land in the same fold. `cv_id_overlap = 0`, 170 usable pairs (58 positives).
Component-based grouping was tried first and is wrong — the positives chain into one
giant component, leaving folds with no positives (head recall 0.000, 2026-12-17).

| scorer (leak-free CV) | precision | recall | F1 |
|---|---|---|---|
| mem's current gate (cos>=0.90 OR jac>=0.80) | 0.000 | 0.000 | 0.000 |
| token Jaccard, threshold on train | 0.600 | 0.672 | 0.634 |
| MiniLM cos alone, threshold on train | 0.511 | 0.793 | 0.622 |
| frozen MiniLM + trained head | **0.739** | **0.879** | **0.803** |

Reproduce: `experiments/mem-dedup-asym/eval2.py` (add `--write` to export the head).

### Wired
`bin/mem.py consolidate --head` loads `memory/dedup-head.json` (written by `eval2.py
--write`), scores every entity-sharing or cos>=0.25 pair with the 8 features, and
**reports** candidates at or above the exported threshold (0.865) as
`head-candidate` events plus a `head_candidates` count in the report. It never
archives, never merges and never touches the 0.90 gate — precision 0.739 is a
candidate list, not a licence to rewrite memory. Absent the head file the flag is a
no-op (verified: `head_candidates: 0`, no error). Measured on a copy of the live db:
2.8 s without the flag, 6.8 s with it, 146 candidates, and a dry run left the db
counts identical (774 memories / 363 edges / 928 events).

Known false-positive family in the output: digests (`Theme: window` vs `Theme:
windows`, ids 168/171) are extractive indexes over the same memories and read alike.
Excluded from head scoring (2026-12-24, task #1027): `bin/mem.py` skips a pair when
either row is `kind='digest'`, dedupe still sees digests, and
`tests/mem-consolidate-head.sh` pins both directions — the same closure pair reports 0
as digests and 1 as facts. Measured on the live store: 150 candidates before the
exclusion (168/171 in the top ten) against 147 after it, no digest pair in the top ten.
