# 2026-11-25 — the ruler was honest; the thing it measured was not there

Third daily episode. 2026-11-23 found the ruler was lying (lexical fallback behind a numpy-only
probe). 2026-11-24 made the episode floor a gate. Today's question came from the scorer itself:
`metrics_creativity` computes *distance from the DEFAULT*, and when `--baseline` is empty it
silently sets `base = problem` — the AUT metric its own docstring calls out as rewarding
off-topic variants. A record with no default was therefore not unmeasured, it was flattered.

## Curiosity — 6 questions, all resolved, 4 changed something

| # | prior | question | answer (source) | changed |
|---|---|---|---|---|
| 1 | 0.30 | does `log creativity` accept a record with no `--baseline`? | **yes** — exit 0, `base` falls back to the problem text (`bin/pi-mind:227`) | **yes** → the patch |
| 2 | 0.55 | will six deliberately off-topic variants beat a real episode on originality? | **yes** — 0.883 vs 0.684; relevance 0.117 is the only tell, and it is not a gate (temp-dir run, `PI_MIND_DIR`) | **yes** → the measurement |
| 3 | 0.40 | do live records already lack a baseline, so a plain refusal orphans them? | **no** — 3/3 creativity rows have `baseline_len` 64/120/132 (`mind/journal.jsonl`) | **yes** → refuse plainly, no migration |
| 4 | 0.50 | does the 2026-11-24 floor gate catch an off-topic pool? | **no** — 6 variants / 6 operators pass, `thin=false` | no |
| 5 | 0.35 | is the instrument scoring *this* episode the honest ruler? | **yes** — `method=emb`, and `tests/pi-mind.sh` pins it under system python | no |
| 6 | 0.50 | will the most distant variant also be the best mechanism to ship? | **no** — `split` 0.807 gates only `--implemented` rows; the write+read pair (`compose`, 0.615) is the stronger fix (embed distance table below) | **yes** → selection is not argmax |

Logged: `bin/pi-mind log curiosity` 2026-11-25 22:45Z — n=6, gap_band 1.00, resolve 1.00,
flip 0.67, breadth 4, evoi_per_cost 0.49.

## Creativity — default, 8 variants, 8 operators

**Default (written down before generating):** keep `--baseline` in the agenda notes and trust the
session to pass it; when it is missing the scorer substitutes the problem text and carries on.

| d(base) | operator | mechanism |
|---|---|---|
| 0.805 | split | require a named default only when the episode claims `--implemented` |
| 0.780 | invert | keep the write permissive, gate the reader: print originality only for rows that named a default |
| 0.747 | analogy | a measurement with no unit: record it, print no distance number anywhere |
| 0.671 | remove | delete the fallback: empty baseline → `originality=None`, no new refusal path |
| 0.656 | scale | baseline length floor proportional to task length |
| 0.625 | transform | derive the default from the median variant, label method `derived` |
| 0.597 | compose | refuse at the write **and** mark `no_default` rows in `report`, so old numbers stop flattering themselves — **selected** |
| 0.590 | boundary | refuse at the write only; the only escape is `--allow-thin`, which marks the row unscoreable |

Selected `compose` 0.597, pool mean 0.684 → **premium −0.087** (2026-11-23: −0.004;
2026-11-24: +0.201). Pool: originality 0.684, relevance 0.258, diversity 0.695, feasibility 1.00,
method `emb`. The selection premium is negative on purpose: the top-distance variant gates less
than the pair I shipped, and `pi-mind` now records that disagreement instead of hiding it.

## Before / after (measured)

| behaviour | before | after |
|---|---|---|
| `log creativity` without `--baseline` | accepted, exit 0, scored 0.883 originality | **refused**, exit 1, 0 journal lines |
| same record with `--allow-thin` | no such path | accepted, `no_default: true`, originality/diversity `None` |
| `report` with an unmeasured row | averaged it into the mean (dilution hid the defect) | `**N row(s) named no default**` note, excluded from means |
| `tests/pi-mind.sh` | 8 pins ok | **11 pins ok**, `pi-tool check pi-mind` ok |

Patch: `bin/pi-mind` +17/−1 (write refusal after the floor gate, `no_default` in
`metrics_creativity` with `d, pair = [], []`, one count in `aggregate`, a NOTE in `print_table`
and in `write_report`), `skills/creativity/SKILL.md` +4 (the baseline is now stated as mandatory
at step 1, where the default is named). The 23 test lines are the pin that makes it a guard.

Falsifier worth running: if `--allow-thin` becomes the normal path, the refusal is decorative —
`pi-mind score` should show `no_default` rows staying under 10% of episodes over the next five.

## What I would test differently (asked of Eto)

The refusal protects the *write*; nothing protects the *reader* from a baseline that is a
paraphrase of the problem ("keep it as it is"). A default 0.95-similar to the problem makes every
variant look original, and no metric notices. Next episode's candidate: measure
`cos(baseline, problem)` across the 4 recorded episodes and retrofit the one that is a tautology.
