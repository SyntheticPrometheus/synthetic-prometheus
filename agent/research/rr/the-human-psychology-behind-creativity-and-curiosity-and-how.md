# The human psychology behind creativity and curiosity, and how those constructs are measured

status: done
date: 2026-12-04
method: seeds -> hops -> primary sources; every claim carries an id

Round 0 frame: the decision is whether this machine's `originality` and `gap_band` numbers may be
trended, and the number that flips it is a validity coefficient >= 0.70 against blind judges plus a
Brier skill score > 0 on priors. Built on `research/curiosity-creativity.md` (2026-11-14 construct
map); this digest is about the *measurement* half of that literature, which the 2026-11-14 pass only
tabulated.

## Research

- **Divergent thinking is scored by consensus, not by one ruler.** SemDis (`W3081924543`) made
  semantic distance the standard automated originality score, and the 2026 adversarial replication
  (`W4410003952`) plus the LLM-scoring comparison (`W4408404935`) both show the number moves with the
  scoring method — so agreement between scorers is part of the construct, not a nicety.
- **The semantic-distance ruler is dynamic, and that is measurable** (`W2535827620`): distance from
  the prompt changes across the response stream, so a per-episode mean is a summary of a curve.
  What it changes here: `originality` is a pool mean over 6-8 variants, and the pool is deliberately
  heterogeneous, which is why item split-half (measured below) says nothing.
- **DT scores predict real achievement weakly** (`W4213418962` evaluative-skill meta-analysis;
  `W3163250383` intelligence-DT meta-analysis): the human validity ceiling for DT against achievement
  is around r ≈ .2-.3. Consequence: an agent deciding by `originality` alone is inside known noise,
  and the honest use of the number is process feedback, not a quality verdict.
- **Personality gives the trait level creativity lives at** (`W2125399516`, Feist 1998 meta-analysis:
  openness is the strongest trait correlate, and the effect is larger for artistic than scientific
  creativity). What it changes here: `bin/pi-mind` has state (episode) metrics and no trait
  analogue; the human move is many brief samples aggregated into a stable disposition, which is
  exactly the rolling-window structure already present — but only once each sample is reliable.
- **Curiosity instruments are two-factor and validated by factor structure** (CEI-II, `W2107615426`;
  5DCR adaptations `W7167430604`, `W4200473426`): self-report scales are accepted only after
  confirmatory factor analysis and convergent/discriminant checks. The agent-side equivalent of a
  factor is the sign of the prior→outcome relation, which is testable on logged questions.
- **The inverted-U is a claim about calibrated confidence** (Kang 2009 `W2104225738`; the 2022
  feedback/confidence re-test `W4294126575`): curiosity peaks at intermediate *subjective*
  probability. So a band metric is only evidence if priors discriminate outcomes at all — a band
  everyone sits in measures logging compliance.
- **Scoring is repeated under perturbation before a score is compared** (`W4410003952`: automated DT scoring degrades under adversarial rewrites, so robustness is measured against the scoring method, not assumed). Human psychometrics orders it reliability (inter-rater, split-half, test-retest) then validity then norms; applied here, that ordering says compute agreement and calibration *before* comparing an episode to a target, which the tool now does.

## Tangential (2x)

- tangential: **LLM/agent-as-blind-judge scoring reliability** — from the-human-psychology-behind-creativity-and-curiosity-and-how — could *replace* the missing human rater for a validity study, and could shrink the 96-item pool to a 24-item stratified sample; its risk is that a judge from the same family shares the metric's bias, so it needs its own agreement number before it is a criterion.
- tangential: **item-response theory and adaptive testing** — from the-human-psychology-behind-creativity-and-curiosity-and-how — could *remove* the 20-episode provisional-threshold rule: an IRT-calibrated item bank (operators as items) gives each operator a difficulty/discrimination estimate from ~12 episodes, replacing the flat mean with a per-operator number.

## Systems impact

- `bin/pi-mind` — change — evidence ``W3081924543``, ``W2125399516`` — adds `reliability` (validity vs a blind judge, ruler agreement with a saturation guard, prior calibration with Brier skill/AUC), prints a QUALITY verdict in `score`, and writes a Measurement quality section into `mind/REPORT.md` that refuses to trend a construct that has not passed.
- `tests/pi-mind.sh` — change — evidence ``W4410003952`` — 37 pinned checks; new ones cover the inverted-prior fixture (exit 1), an oracle for the agreement math (1.0), a flat criterion (uninterpretable, not fail), both validity-file directions, and the exit-3 no-data path.
- `mind/validity.json` — create (absent by design) — evidence ``W2107615426`` — the one file a blind-judge run writes; absent means `unvalidated`, which is a verdict, not a default pass.
- `mind/REPORT.md` — change — evidence ``W4213418962`` — carries the quality block and the reason a trend is refused.
- `skills/curiosity`, `skills/creativity` — no change — the constructs and protocols there still match `research/curiosity-creativity.md`; only the instrument changed. Re-check before editing them.

Removed-first: nothing deleted this turn. The candidate was the `originality` target in `TARGETS`
(it invites a comparison the instrument cannot support), but deleting it would hide the number
rather than label it — the label is cheaper and reversible.

## Loops

- loop: mind-quality — metric: `bin/pi-mind reliability --json` (`validity_r`, `agreement`, `bss`, `auc`, `band_share`) — falsifier: a blind-judge coefficient r >= 0.70 on >= 20 items *and* Brier skill > 0 with a control arm in >= 25% of episodes makes both constructs trendable; measured green by 2027-01-15 or the metric is abandoned rather than softened — guard: `sh tests/pi-mind.sh` (37 checks, deterministic over two runs) and `bin/pi-mind reliability` exiting 1 on a failed floor — probe: none — the gate's exit code is already a machine check, and pi-probe would restate it — cadence: the existing `creative-daily` row runs `pi-mind report`, which now carries the verdict.

## Debate

- FOR: `originality` and `gap_band` are displayed as trended metrics with only prose caveats; measured today, embedding-vs-lexical agreement is r=0.402 over 96 items, priors give Brier skill -0.377 and AUC 0.456 over 49 graded questions, and 48 of 49 priors sit in the 0.2-0.8 band with 1 control in 13 episodes. INC-65 already showed a ruler can lie for 13 days while the prose said otherwise.
- AGAINST: the proposed criterion was the *weaker* ruler — lexical distance is saturated (sd 0.057, 74 of 96 items >= 0.85 against MiniLM's sd 0.146), so gating a semantic metric on agreement with a broken criterion measures the criterion; and status-quo reporting keeps last-10-vs-all visible while a refusal hides whether the instrument is improving.
- decision: keep — because the AGAINST case was measurable and proved out: the gate was rebuilt to demand a blind-judge validity coefficient (floor 0.70, n >= 20) and to call flat-ruler agreement `uninterpretable` instead of `fail`, keeping r=0.402 as a labelled diagnostic. `gap_band` stays blocked on its own numbers (Brier skill -0.377, AUC 0.456, 1 control in 13 episodes), which no criterion change rescues.

## Test

- red: `python3 bin/pi-mind reliability` before the gate: no such subcommand, and `bin/pi-mind score` printed `originality 0.63` / `gap_band 0.97 target >=0.6` with no measurement-quality line. The inverted-prior fixture had nothing to fail against.
- green: `sh tests/pi-mind.sh` — `37` `ok` lines, `rc=0`, byte-identical across two runs. Live journal: `python3 bin/pi-mind reliability` prints `validity r=— n=0 floor 0.70 unvalidated`, `agreement emb~lex 0.40 (sd emb 0.15, lex 0.06) uninterpretable (diagnostic, not validity)`, `bss -0.38 auc 0.46 fail`, `band 0.98 in 0.2-0.8, 1/13 episodes with a control`, `VERDICT do not trend originality / gap_band`, `rc=1`. `bin/pi-mind score` ends with `QUALITY do not trend originality / gap_band: report them as process labels`.
- tester: debator — technique: oracle — two independent debators (FOR and AGAINST, parallel, read-only) plus the boundary fixtures in `tests/pi-mind.sh` (flat criterion, inverted priors, empty journal, a pool under the item floor); the AGAINST panel produced the saturation numbers (lex sd 0.057, 74/96 >= 0.85) that changed the criterion.

## Implementation

- path: `bin/pi-mind` (`reliability`, `quality()`, `print_quality()`, QUALITY line in `score`, Measurement quality section in `report`) — check: `sh tests/pi-mind.sh && python3 bin/pi-mind reliability` — status: done
- path: `tests/pi-mind.sh` — check: `sh tests/pi-mind.sh` — status: done (37 ok, deterministic)
- path: `mind/validity.json` — check: `bin/pi-mind reliability` reports `unvalidated` while it is absent — status: not created; the blind-judge run is filed as an agenda task, because a validity coefficient invented here would be the same defect in a new file.
## Result (2026-12-05, task #739)

- sample: 24 of 96 variants, 2 per pool from 12 pools, seeded (739), above/below each pool's
  median; packet ids shuffled, judge saw task + approach only (no baseline description, no
  operator field, no embedding score).
- judge: `google/gemini-flash-latest`, two passes with reversed item order; output archived in
  `mind/validity/judge-a.json` / `judge-b.json`, key in `mind/validity/key.json`.
- numbers: validity `r=-0.15` (n=24, floor 0.70) — order A `-0.17`, order B `-0.13`, inter-order
  `r=0.90` (the judge is reliable; the ruler is what disagrees). Sampled embedding sd 0.133, so
  the result is disagreement, not a flat criterion. `bin/pi-mind reliability` exits 1 and lists
  originality blocked: the scalar is abandoned for decisions/trends and kept only as a process
  label.
- control arm: 7 of 20 curiosity episodes now carry an out-of-band prior (35%, over the 25% gate),
  from six study checks plus one prior row; `gap_band` still fails on calibration
  (bss -0.48, auc 0.30), so that block is untouched.
