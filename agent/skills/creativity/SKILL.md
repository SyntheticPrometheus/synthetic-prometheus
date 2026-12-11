---
name: creativity
description: Generate non-default solutions that survive a hard test — name the default baseline, produce six or more variants through four or more named operators, screen feasibility first, then select on originality deliberately, and record whether the trial worked. Use for design decisions with more than one plausible approach, stuck debugging, naming/API choices, bottleneck work where the obvious answer is unsatisfying, and whenever you are about to do the first thing that came to mind. Pairs with the curiosity skill and bin/pi-mind.
---

# Creativity — variants that beat the default and still work

Evidence base: `~/.pi/agent/research/curiosity-creativity.md` §2–§3 (Runco & Jaeger's
novelty+effectiveness definition; Mednick's associative recombination; Simonton's blind
variation + selective retention; Geneplore; Gentner/Gick–Holyoak analogy; SemDis semantic
distance; Sio & Ormerod incubation; Rietzschel's selection bias; LLM ideation evidence
2409.04109, Doshi & Hauser 2024). Metrics: `bin/pi-mind`.

The one-line version: **creativity = a non-default variant that passes the check.** Novelty
without a test is noise; craft without variation is the default.

## The loop

**1. Name the problem and the default.** Write the competent, obvious solution — the one a
careful engineer does without thinking. Creativity is measured as *distance from that baseline
that still passes*, so `--baseline` is mandatory: `pi-mind log creativity` refuses a record
without one (2026-11-25: the old fallback to distance-from-problem scored six off-topic
variants — sourdough, a haiku, a dog — originality 0.883 against a real episode's 0.684). Also list the hard constraints (tests, budget, compatibility, safety) and
the soft preferences separately.
*Done when:* the default is one sentence, and hard vs soft constraints are separated.

**2. Generate ≥6 variants through ≥4 distinct operators.** Suspend criticism here; evaluation
belongs to step 3. Each variant gets an operator tag, a one-sentence description (≥8 words: the
mechanism *and* the expected effect — terse labels make the semantic-distance metrics noise), and
the check it would have to pass. The operator deck (pick different ones, not different words for one):

| operator | prompt |
|---|---|
| **recombine** | steal a mechanism from a distant domain (biology, markets, compilers, logistics); state the mapping |
| **invert** | reverse the goal, the data flow, or the burden ("what if the caller did this?") |
| **subtract** | delete a constraint, dependency, layer, or step; what survives? |
| **scale** | 10× and 0.1× the size/latency/frequency; what breaks first? |
| **analogize** | structure-map a known solution: source relation → target relation, plus one prediction |
| **represent** | change the representation (graph, table, diff, state machine, proof) |
| **extreme** | design the best/worst case on purpose, then interpolate |
| **exploit-unused-asset** | use something already present: an existing index, permission, cache, model, or data |

*Done when:* ≥6 variants, ≥4 operators, every variant tagged with its acceptance check.

**3. Screen feasibility first — but only hard constraints.** Kill variants that cannot pass the
check within budget, and record the kill reason. Do not rank originality yet: judging both at
once is how the feasible-but-dull idea wins (Rietzschel 2010).
*Done when:* survivors and kills are listed with reasons.

**4. Rank originality independently.** Two signals: semantic distance from a written-down default
(`bin/pi-mind` computes it with MiniLM), and a blind second opinion for anything that matters
(`verifier` subagent, or a fresh-context reader — self-evaluation is unreliable, 2409.04109).
Keep the variant archive: failed variants are stepping stones, not waste.
*Done when:* survivors carry an originality rank and one sentence of why.

Laya is **not** that blind opinion, measured 2026-11-23 (`research/creative-days/2026-11-23/`):
13 of 14 pairwise "which changes the mechanism more" answers were the first-listed option —
position bias wearing a probability — and its on/off-topic `noul` scored 12/14, erring exactly on
the boundary. An independent judge that always says "the first one" is worse than none, because
it looks like corroboration. Distance-from-default separated paraphrase (≤ 0.25) from mechanism
change (≥ 0.44) on the same items, so trust the vector, not the cheap encoder.

**5. Select on both axes, deliberately.** Score feasibility and originality separately, then
choose. Note the **selection premium**: did you pick above the pool's mean originality? A
negative premium is evidence of the feasibility bias in your own head — say so in the record
rather than talking yourself into it. Prefer the non-default when it survives and costs no more
than one budget unit.

`bin/pi-mind log creativity` refuses a pool under **6 variants or 4 named operators** and records
an `--allow-thin` escape as `thin: true` in the journal (2026-11-24): the floor is a gate at the
write, not a sentence in the agenda notes. A day with nothing worth doing is a curiosity log, not
a padded pool. Counts and operator labels are the writer's own claims, so the gate also reads the
text: `pool_distinct()` clusters the descriptions at cosine 0.80 and the write is refused when the
pool has fewer distinct mechanisms than entries — measured in `research/creative-floor` (honest
pools top out at 0.714 pairwise similarity, restatements land at 0.847+), and a row that declares
itself honestly thin carries `thin: true` with `distinct`/`pool_rate`.

**One axis gates; the others report.** On 17 labelled texts, `relevance` (cos to the problem) and
`originality` (distance from the default) correlated **r = −0.908**: the default scored the
highest relevance of all because it reuses the problem's own nouns, and every mechanism change
pays for that in vocabulary. So "relevant AND original" as a hard conjunction selects paras with
the right nouns. Gate on the axis that was validated for the decision, report the other, and
when they disagree read the variant instead of the score.
*Done when:* a variant is chosen with a stated reason and a stated risk.

**6. Trial one variant.** Creativity is BVSR: variation plus *retention through selection*.
Implement or cheaply test the chosen variant; if it fails, that is a result, not a shame — record
it and try the runner-up. Do not ship a variant you have not run.
*Done when:* one non-default variant has been executed or tested, pass/fail recorded.

**7. Incubate when stuck, actively.** The incubation effect is reliable and largest for
divergent thinking, and it shrinks when the break is cognitively demanding (Sio & Ormerod 2009).
So: leave the problem, do low-demand unrelated work (a mechanical cleanup, a walk, sleep), then
return. Grinding harder is the wrong intervention.
*Done when:* you can state the break and what changed on return.

**8. Record the episode.**

```bash
bin/pi-mind log creativity --task "short label" --baseline "the obvious solution" \
  --v "recombine|variant one-line|tried|kept|feasible" \
  --v "invert|variant one-line|0|0|1" \
  --selected v1 --implemented --implemented-ref "#682"
```
`--implemented` is refused without `--implemented-ref`, and the ref must resolve to an agenda
task id (`#682`), a commit in this tree (`git show <sha>`), or an existing path: a row that
claims a ship nobody can point to is not counted in `nondefault` (measured 2026-12-02 — a row
claimed implemented with no link, and a selected variant logged unimplemented with no task filed).
`bin/pi-mind score` reports fluency, flexibility, originality, diversity, feasibility,
selection premium, hit rate, and whether the shipped solution was non-default.

## Calibration rules

- **Distance needs a tether.** Every original variant must state what it preserves from the
  default (the invariant). Otherwise it is a different problem, not a solution.
- **Diversity floor.** If two variants are paraphrases, delete one and generate a different
  operator. LLM ideation collapses toward one idea (2409.04109); collective diversity matters
  (Doshi & Hauser 2024).
- **Constraints are fuel.** Removing *all* constraints produces mush; inverting or tightening one
  is a reliable generator (Acar 2019). Keep the hard ones.
- **Cost ceiling.** A creative solution that costs 10× the default must buy something real. Say
  what, in the same sentence.
- **Blind judge for claims.** "This is more original" said by its author is a hypothesis. Use
  semantic distance plus an independent reader before reporting it — and check the reader's
  position bias first with an A/B asked in both orders, or you are measuring its slot preference.
- **A gate calibrated on prose is not a gate.** Before a threshold kills a variant, ask what the
  score would be if the *default* were submitted. 2026-11-23: the 0.35 relevance gate passed 2/7
  real solutions and 0/6 junk items, and the default scored highest of all 17 texts.
- **mini-c is enough.** Most work is mini-c: a locally new, useful move. Do not wait for Big-C.

## Metrics (computed by `bin/pi-mind`, defined in the research doc §3)

| metric | meaning | provisional target |
|---|---|---|
| `fluency` | distinct variants | ≥ 6 |
| `flexibility` | distinct operators | ≥ 4 |
| `originality` | mean distance from the default (mechanism changed) | rising trend; measured margin 2026-11-23: paraphrase ≤ 0.25, mechanism change ≥ 0.44 |
| `relevance` | mean similarity to the problem statement | **diagnostic, not a gate**: 0.35 rejects 5/7 real solutions (mean 0.27) and 0/6 off-topic controls passed it (2026-11-23, n=17) |
| `diversity` | mean pairwise distance among variants | ≥ 0.25 |
| `feasibility` | share passing hard constraints | ≥ 0.5 |
| `selection_premium` | originality(selected) − pool mean | > 0 |
| `hit_rate` | tried-and-kept / tried | recorded, trend |
| `nondefault` | shipped ≠ baseline | ≥ 0.5 of episodes |

Semantic distance is a validated originality proxy, not a usefulness measure (SemDis). Read
rolling windows; targets provisional until 20 episodes.

**Check `method=` before believing a number.** `pi-mind score` prints it per episode: `emb` is the
MiniLM distance the targets are calibrated against, `lex` is word overlap and comparable to
nothing. Until 2026-11-23 this script had been silently scoring `lex` for 13 days (INC-65), so the
old report's originality 0.94 / relevance 0.03 were a different measure wearing the same name.

## Practice and the standing loop

Fire this skill when: more than one plausible approach exists, you are about to do the first
thing that came to mind, a bug resists the obvious fix, an interface name matters, or a task is
"done" but unsatisfying. Log even small episodes — a design choice with three variants is data.

Weekly:

```bash
bin/pi-mind next      # experiment protocol (e.g. does operator rotation beat free ideation?)
bin/pi-mind report    # trends
```

Monthly-ish: refresh the literature via `research/litwalk.py`, update the digest, close or rotate
the experiment. The research queue in `research/curiosity-creativity.md` §4 is the backlog.

## Failure modes this skill exists to prevent

Novelty theatre · feasibility kill on first contact · one-shot ideation · diversity collapse ·
ungrounded analogy · idea graveyard (variants logged, nothing tried) · "creative" refactor that
breaks the check · waiting for inspiration instead of running an operator.
