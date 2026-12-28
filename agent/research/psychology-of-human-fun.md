# The psychology of human fun — evidence base for GROVE's `fun.mjs`

Compiled 2026-12-25. Method: 34 seed titles resolved on OpenAlex, citation walk depth 2
(350 works) plus a second targeted batch (80), filtered by title/abstract, arXiv frontier
(play, curiosity, playtesting, enjoyment, boredom), every claim tied to a retrievable id.
Raw harvest: `research/walk-fun.json`, `research/walk-fun2.json`,
`research/fun-harvest-1..3.txt`, `research/next-seeds-fun.json`.
Numbers appear only where the abstract states them; "not stated" means I did not read it.

## 0. The decision this can flip

`design/fun.mjs` currently defines fun as **decision value**: how far the best policy
beats the median policy (`best/median-1`), plus `false_choice`. That is a *structural*
property of the choice space. The literature says human fun is a property of the
**player's learning and need satisfaction while choosing**, not of the spread alone.
So the decision is: does GROVE add an experiential layer (competence gain, novelty
decay, uncertainty band) to the deterministic ruler, and if so which one is falsifiable
cheaply? Each candidate below is stated with the observation that would kill it.

## 1. "Fun" is not one construct, and the field says so

- **Fun = learning a pattern, then mastering it** (Koster 2004, `W1521891762`): the book's
  thesis is that games are fun while the player is *learning* their patterns; a solved
  pattern becomes boring. (Book abstract; no quantitative claim to quote.)
- **Intrinsic motivation has three named sources** (Malone 1981, `W1972888601`): challenge,
  fantasy/curiosity — the first theory built from observing *what makes computer games fun,
  not educational*.
- **Games are a definable class, not a feeling** (Juul 2003, `W1597184473`): six necessary
  and sufficient features (fixed rules, variable/negotiable outcomes, valorisation of
  effort, player attachment, voluntary, real-world consequences) — useful as a boundary
  test, useless as a fun meter.
- **"Fun" in HCI is used with at least several incompatible meanings** (Kono & Araake 2022,
  `2209.02308`): a review of non-game HCI finds the term under-defined and the methodologies
  mostly self-report; the paper asks for explicit constructs. Read: a single scalar called
  "fun" is a design convenience, and any ruler must say which construct it measures.
- Design taxonomies (MDA; Lazzaro's four keys) did not resolve to a stable indexed record in
  this walk (the MDA seed landed on Fullerton's *Game Design Workshop*, `W606509746`).
  Treated here as vocabulary, never as evidence.

## 2. Needs, not points: self-determination theory

- **Autonomy, competence, relatedness are the needs that predict sustained engagement**
  (Ryan & Deci 2000, `W4242883546`; needs restated in `W2122517769`): intrinsic motivation
  depends on social-contextual conditions that support them.
- **Games satisfy these needs, and that is the "pull"** (Przybylski, Rigby & Ryan 2010,
  `W2023062420`): the SDT account of game motivation. Abstract not indexed in this walk —
  cite as theory, not as a measured effect.
- **Need satisfaction measured in the wild** (2022, `W4211062280`): videogame play and
  wellbeing tracked across pre/during COVID; need satisfaction and passion mediate effects.
- **The instrument a designer can actually use** (PXI validation, 2019, `W2980615522`):
  player experience measured at the level of *functional and psychosocial consequences* —
  i.e. the chain "design choice → experience → consequence" that `fun.mjs` currently skips.
- **Rewards can subtract from this** (Deci, Koestner & Ryan 1999, `W2007851141`): across 128
  studies, engagement-, completion- and performance-contingent rewards undermined free-choice
  intrinsic motivation, d = −0.40, −0.36, −0.28. This is the strongest caution for a game
  whose loop is "buy node → income up → Harvest".

## 3. Flow, challenge–skill, and the conflation problem

- **Flow** (Csikszentmihalyi 2000 ed., `W3094134784`): enjoyment in work and play arises when
  challenge and skill are matched and attention is absorbed; the book is the origin, not a
  measurement.
- **GameFlow** (Sweetser & Wyeth 2005, `W2108682032`): eight elements — concentration,
  challenge, skills, control, clear goals, feedback, immersion, social interaction — an
  explicit attempt to make enjoyment evaluable.
- **But "flow" and "immersion" do not survive as separate constructs** (2018,
  `W2890095514`): a review concludes they do not substantially differ in current studies and
  that more evidence is needed to justify separating them. Read: two labels, one measured
  thing — do not add both to a rubric and call it two dimensions.
- **Difficulty can be closed-loop** (2009, `W2005451131`): dynamic difficulty adjustment via
  real-time anxiety feedback — feasible, but it optimises arousal, not fun.

## 4. Uncertainty, information and prediction error — the mechanism layer

- **Curiosity is an information gap** (Loewenstein 1994, `W2160269795`): curiosity is
  modelled as a discrepancy between what one knows and wants to know, i.e. a *reference-point
  shift*, not a Drive. This is the cleanest psychological warrant for "the next unlock is
  visible but not affordable".
- **Novelty/complexity has an inverted-U hedonic value** (Berlyne 1970, `W2084976085`):
  the arousal-value hypothesis; moderate collative novelty is preferred. Abstract not
  indexed; the inverted-U is the claim normally attributed to this paper.
- **Dopamine signals reward prediction error** (Schultz, Dayan & Montague 1997,
  `W2117726420`; restated 2011, `W2050233777`): phasic midbrain dopamine encodes the
  difference between predicted and received reward, a global teaching signal. Read: a reward
  the player can predict exactly has no teaching signal left — which is precisely what a
  deterministic income curve becomes after the pattern is learned.
- **Curiosity as learning progress, computed** (Oudeyer 2018, `1802.10546`): intrinsic
  reward from improvement in prediction, which lets an agent seek learnable novelty; the
  argument is that curiosity-driven learning finds rare-reward solutions.
- **Harder is more enjoyable to watch; danger is not** (Chou et al. 2026, `2605.30864`,
  N=864, 24 procedurally varied Flappy-Bird clips): participants preferred clips where the
  player appeared to complete *more difficult* courses, while apparent *dangerousness* did
  not predict enjoyment. This is the closest thing to a controlled experiment on the
  difficulty→enjoyment link, and it separates difficulty from stakes.

## 5. The loop: adaptation, peaks, and the compulsion trap

- **Hedonic adaptation is the default** (2012, `W2143725060`): the hedonic adaptation
  prevention model — gains decay unless variety and appreciation are maintained; this is
  why a fixed income curve stops being fun before it stops being optimal.
- **Memory of an episode is its peak and its end** (Kahneman et al. 1993, `W2127283001`):
  subjects who kept a hand in 14 °C water 60 s and then 30 s longer at a marginally warmer
  15 °C *chose the longer trial* — duration is discounted, the end dominates.
- **Anticipation is asymmetric** (2020, `W3016939514`): savoring of positive events versus
  dread of negative ones produce opposite time preferences — waiting can be the fun part,
  which is the theoretical cover for idle games.
- **Pleasure and compulsion are distinguishable processes** (2026, `W7221111656`, n=2259,
  725 followed one year): hedonic and compulsive game use have distinct associations with
  involvement after controlling reward sensitivity and compulsivity. Read: "time spent" is
  not a fun metric; it is a mixed metric that can rise while fun falls.
- **Random reward mechanisms are gambling-adjacent by class** (2019, `W2979298944`):
  a categorisation of RRMs, isolated vs embedded economies, all with gambling-like features.
  A game shipping a seed shop should know which side of that line it is on.

## 6. Play is older than games (why "fun" is not a UI property)

- **Play signals exist to keep play from becoming fight** (Bekoff 1995, `W1969979059`): the
  canid bow is placed before actions that would otherwise read as dominance or predation.
- **Rough-and-tumble runs on negotiated signals** (Pellis et al. 2015, `W1595269884`):
  signals range from borrowed/emotional to play-unique/cognitive; complexity rises with
  social complexity.
- **PLAY and SEEKING are primary emotional systems** (Pankseppian affective neuroscience
  review, 2019, `W2909598371`): seven cross-species systems, including SEEKING (appetitive
  exploration) and PLAY. Read: the appetite being served is exploration, and a game that
  removes exploration and keeps reward is feeding a different system.

## 7. Idle and incremental games specifically

- **Waiting is the mechanic, not the failure** (`"It Started as a Joke"`, 2019,
  `W2981685655`, interviews with six designers of six games): active withdrawal is an
  essential part of idle gameplay, and the design vocabulary for it is thin even among its
  makers. Read next to `W3016939514`: the offline period is anticipation, and its payoff is
  the return.

## 8. Measurement: what the field trusts, and what it does not

- **GEQ** (`W2469221915`): modular self-report — core, social presence, post-game, plus a
  concise in-game version. Validated instrument, still self-report.
- **PXI** (`W2980615522`) is the one built *for* games-user-research decisions, at
  functional/psychosocial consequence level.
- **EGameFlow** (2008, `W1993214795`) exists for learning games; same flow skeleton.
- **The honest state of "fun" measurement** (Kono & Araake 2022, `2209.02308`): constructs
  are used loosely and value claims rest on self-report; the review's recommendation is to
  state the construct.
- Cross-reference: `research/rr/ai-subagent-playtesters-entertainment-feedback-that-is-allow.md`
  — LLM simulators are differential instruments only (MeepleLM heterogeneity helps; *Lost in
  Simulation* shows absolute success rates shift up to 9 points across models), and LLM
  playtesters buy difficulty and crashes, not experience.

## 9. Recursive layer — each answer opened a cheaper question

The recursion rule used here: a finding is only worth recording if it names the next
question and the instrument that would settle it. Ten open branches, in the order I would
spend on them:

1. **Does decision value correlate with competence gain?** Instrument: per-run change in
   "choices the player could not have made 60 s earlier" versus `fun.mjs` dv across policy
   families. Kills the current ruler if r ≈ 0.
2. **Is there a measurable novelty decay?** Instrument: distinct mechanics encountered per
   minute; Koster/Berlyne predict enjoyment peaks while the count rises. Falsifier: flat
   enjoyment across a build with a deliberately flattened mechanic schedule.
3. **Uncertainty band vs. skill.** Chou 2026 separates difficulty from danger; GROVE's
   Harvest hold is a stakes knob, not a difficulty knob — measure whether hold changes felt
   difficulty at all (panel + a difficulty oracle).
4. **Does showing the next unlock's payoff change enjoyment without changing dv?** This is
   the known UI defect from the panel run; test as a blind A/B with dv held fixed.
5. **Reward contingency audit.** Deci 1999 predicts engagement-contingent rewards (tap to
   keep income) undermine; growth-contingent (buy to unlock) do not. Instrument: free-choice
   return rate after a reward is removed, not a rating.
6. **Anticipation is a design variable.** Savoring asymmetry says an offline gap with a
   visible accruing number is fun; test gap length against return rate (idle-game literature
   has no number for this).
7. **Compulsion check.** Any metric that rises with time-on-task must be paired with a
   pleasure/compulsion split (`W7221111656`), or the design's success criterion is
   indistinguishable from the disorder criterion.
8. **Social presence**: GameFlow's eighth element is untested in GROVE; a single shared
   leaderboard is the cheapest probe, and GEQ's social-presence module the instrument.
9. **Peak-end vs. steady income.** If memory is peak+end, a loop that ends every session on
   a Harvest should be remembered better at equal total payout. Test: two builds, equal
   totals, different end alignment.
10. **What would make the fun model wrong?** `fun.mjs`'s dv is a *ratio* and is sensitive to
    median collapse (see DECISIONS.md 2026-12-02: dv 348%→264% while FUN fell 1.311→1.131).
    The literature gives no warrant for a single scalar; the guard should be "dv is a
    necessary, never sufficient, condition", asserted in code.

## 10. Gaps and conflicts

- **Koster vs. the reward literature**: "fun is learning" and "dopamine is prediction error"
  agree that predictable reward is dead, but neither says how fast a mechanic stops teaching.
  No paper in this walk gives a decay rate; that is a measurement GROVE can own.
- **Flow vs. immersion** is a live disagreement, not settled vocabulary (`W2890095514`).
- **Absolute enjoyment ratings are not trustworthy** across instruments or models; every
  design gate here should be differential (A/B with a control), matching the prior panel
  doc's conclusion.
- **Idle-game scholarship is thin and mostly qualitative** (six designers, `W2981685655`);
  any strong claim about waiting being fun is extrapolation from savoring research.
- **Age/culture**: nothing in this walk separates "fun" for adults from play in children;
  Panksepp's PLAY system is cross-species, which is a claim about circuitry, not about a
  modern player's taste.

## 11. Implications for GROVE (concrete, falsifiable)

- Keep `fun.mjs`: it is the only ruler that costs 0 and is deterministic. But relabel what
  it measures: **choice-space spread**, not fun.
- Add one cheap experiential probe per build, in this order: (a) novelty count (new mechanic
  ids encountered per minute), (b) competence delta (newly affordable choices per minute),
  (c) an end-alignment check (does the session end on a Harvest?). None needs an LLM.
- Never let time-on-task or engagement alone gate a build (`W7221111656`, `W2007851141`).
- Any new metric ships with a falsifier and a red test, per the PDSA rule already in force
  for this project (`design/gate.mjs`, `DECISIONS.md`).
