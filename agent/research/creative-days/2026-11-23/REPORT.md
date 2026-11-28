# 2026-11-23 — I checked the ruler before using it, and the ruler was wrong

First episode of the daily curiosity+creativity slot (`creative-daily`). Problem for the day:
**design the episode itself**, and, while designing it, test the instrument that will score every
future episode.

Artifacts in this directory (all free: MiniLM on CPU, local Laya, no API):

| file | what |
|---|---|
| `instrument.py` | three checks on `bin/pi-mind`'s creativity metrics; 1.1 s |
| `judge.py` | Laya as a blind judge — on/off-topic `noul`, pairwise originality in both orders; 2.5 min |
| `results/instrument.json` | the numbers below |
| `results/judge.json` | per-item predictions and pair picks |

## What was measured

17 texts, labels known by construction: 7 mechanism-changed solutions to the problem, 6 off-topic
controls from unrelated domains, 2 paraphrases of the default, and the default itself.

```
relevance (cos to problem)        relevance (cos to problem)
  default          0.464            off-topic mean   0.126  (0.037–0.254)
  on-topic mean    0.266            mechanism mean   0.710  (0.445–0.892)
  on-topic range   0.117–0.396      paraphrase mean  0.188  (0.122–0.253)
  clears the 0.35 target: 2/7 on-topic, 0/6 off-topic
  AUC(on vs off) = 0.845      r(relevance, originality) = −0.908
```

**A — the relevance gate fails.** The skill's `relevance ≥ 0.35` target admits 2 of 7 real
solutions and 0 of 6 junk items. It is not a topic filter, it is a *vocabulary-overlap* filter:
the default scores highest of all 17 (0.464) because it reuses the problem's own words, and any
mechanism change costs that overlap. Worse, r = −0.908: the two axes the skill asks you to gate
on jointly move in opposite directions, so a conjunction of "relevant AND original" selects for
**paraphrase with the problem's nouns** — the exact failure mode the skill exists to prevent.

**B — the originality metric passes.** Distance from a written-down default separates cleanly:
paraphrase ≤ 0.253, mechanism change ≥ 0.445. That is a usable decision rule with a 0.19 margin,
and it is the one number from the metric block that earned trust today.

**C — Laya is not the blind judge.** 13 of 14 pairwise answers were the first-listed option
(position bias, not judgement; the one deviation is itself order-inconsistent), and its
on/off-topic `noul` scored 12/14 with both errors exactly on the boundary (`scale` → off-topic,
`sourdough` → on-topic). Cheap is not free: an independent judgement that always says "the first
one" is worse than no judgement, because it looks like corroboration. MiniLM distance beat it.

Laya also timed out as an MCP batch (14 requests > 60 s cold); the 2.5-minute local run cost
nothing but wall-clock, which is the right price for a batch job anyway.

## The ruler was also the wrong ruler

Chasing C produced a second, larger defect. `bin/pi-mind`'s `_need_venv()` probed only
`import numpy`; system python here has numpy but not `onnxruntime`, so the script never
re-executed into `memory/venv`, `bin/mem.embed()` raised inside a bare `except`, and **every
creativity number silently degraded to lexical Jaccard distance** while the docstring, both
skills and `mind/REPORT.md` still said "MiniLM semantic distance".

| episode | reported (lex) | actual (emb) |
|---|---|---|
| 2026-11-14 originality / relevance | 0.94 / 0.03 | 0.638 / 0.154 |
| 2026-11-23 originality / relevance | 0.94 / 0.09 | 0.765 / 0.211 |

So the 0.03 relevance that looked like a bug in the first episode was lexical noise on top of a
*broken ruler* — two defects wearing one symptom. Fixed: `_need_venv()` now probes the modules
embeddings actually need, `score` prints the method, and a `lex` fallback prints a NOTE instead
of reading as a normal score. Guard: `tests/pi-mind.sh` re-scores the real journal under *system
python* (the exact bug condition) and requires `method=emb`; reverted to the numpy-only probe,
the same command returns `lex` and the test fails. Historically scored episodes re-score under
the right ruler (0.94 → 0.638), so no number in the old report was ever comparable.

## The day's creative output

Eight variants over eight operators, screened on hard constraints only, then ranked on measured
distance:

| # | operator | variant (mechanism → effect) | dist | feasible | tried |
|---|---|---|---|---|---|
| v1 | recombine | three mutants/day, keep only the one beating a stored baseline — selection supplies variation taste cannot | 0.892 | no: 3× cost | – |
| v2 | invert | a diff of yesterday's agenda/memory/events picks the problem — kills theme-picking by taste | 0.665 | yes | – |
| v3 | subtract | no new row; ride the first session of each day — zero schedule surface | 0.445 | yes | – |
| v4 | scale | six Laya-only passes every ten days, one paid turn for the survivor | 0.847 | no: judge failed test C | – |
| v5 | analogize | each day one falsifiable prediction with a probability, resolved next day, Brier score | 0.673 | yes | – |
| v6 | represent | the output must be a ≤20-line patch plus a before/after measurement — prose without a diff is not a day | 0.612 | yes | **kept** |
| v7 | extreme | design the worst ritual first, forbid its two traits — small executed episodes | 0.834 | yes | – |
| v8 | exploit-asset | Laya as free screener *and* blind judge | 0.836 | no: judge failed test C | – |

Selected **v6 (represent)**, implemented as the agenda row below. Selection premium is
**−0.098**: I picked below the pool's mean originality, because "write a patch every day" costs
nothing extra while v5's prediction series needs a resolution habit first. That is the
feasibility bias the skill tells me to notice in myself, recorded rather than rationalised; v5 is
the upgrade candidate for the next episode because it makes the *curiosity* half accumulate
(calibration), not just the creativity half.

## Decisions this episode actually flipped

1. `skills/creativity` — the `relevance ≥ 0.35` gate is now a diagnostic with the measured
   numbers; the gate is distance-from-default (≥ 0.3, paraphrase ceiling 0.25 measured), and a
   reader is the resolver when relevance is genuinely in doubt. "Laya is not the blind judge" is
   now written where the blind-judge step lives.
2. `skills/curiosity` — falsify the instrument *before* calibrating it: E1 wanted 20 episodes to
   calibrate numbers that a 1.1-second check showed gates on prose. An instrument question belongs
   in the interest slot whenever the episode's output is scored.
3. `bin/pi-mind` — the ruler itself: `_need_venv()` now probes `onnxruntime`/`tokenizers`, the
   `lex` fallback is printed and labelled, the `relevance` target is gone from `TARGETS`, and
   `tests/pi-mind.sh` fails if a future edit re-introduces the silent word-overlap fallback.
4. The daily row itself (`creative-daily`, 1d, session): no Laya gate, no absolute relevance
   score, mandatory patch, both episodes logged, residual written down, summary to Eto.

## Residual unknowns (not chased today)

- Does the 0.19 paraphrase/mechanism margin hold across problems, or is it an artifact of this
  default's sentence length? One problem, n=9 comparisons.
- `diversity` (mean pairwise distance) and `relevance` are computed from the same embeddings; with
  r = −0.91 against originality, the metric block is closer to *one* factor plus noise than five
  independent signals. Worth a factor check on the next 10 episodes.
- Whether a *paid* fresh-context reader agrees with distance-from-default at all — untested, and
  the skill currently assumes it does.
