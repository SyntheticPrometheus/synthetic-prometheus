# Pedagogy for mentoring without giving the answer

Question (owner text, 2026-12-10): mentor someone so they learn to do things themselves, through
inquiry and productive struggle, without handing over the answer. What do the primary sources
actually measure, and what protocol follows?

Decision this could flip: whether a mentoring turn opens with an explanation (the default, and what
a helpful-feeling assistant does) or with a designed attempt plus one question. Prior 0.35 that
"asking questions" alone was sufficient; posterior 0.05 after Alfieri 2011 and Kirschner 2006.

## The apparent contradiction, resolved

Two literatures look opposed and are not:

1. **Minimal guidance fails.** Kirschner, Sweller & Clark 2006 argue from cognitive load that
   unguided discovery, PBL, experiential and inquiry teaching ignore working-memory limits
   (`10.1207/s15326985ep4102_1`, 10,368 citations). Alfieri et al. 2011 meta-analysed 164 studies:
   unassisted discovery loses to explicit instruction at d = −0.38 (95% CI −0.44, −0.31), while
   **enhanced** discovery — feedback, worked examples, scaffolding, elicited explanations — wins at
   d = +0.30 (0.23, 0.36) (`10.1037/a0021017`).
2. **Being told first also fails, for transfer.** Kapur's productive failure: eleventh-grade
   kinematics groups that failed at ill-structured problems before instruction beat the
   well-structured-first group on near and far transfer (`10.1080/07370000802212669`); in math,
   solve-first matched teach-first on procedural knowledge and beat it on conceptual understanding
   and transfer, with the count of student-generated solutions predicting outcomes
   (`10.1111/cogs.12107`). Sinha & Kapur 2021, 53 studies / 166 comparisons: PS-I over I-PS at
   g = 0.36 (0.20, 0.51), 0.37–0.58 at high fidelity, 0.87 bias-corrected; **reversed** for grades
   2–5 and domain-general skills (`10.3102/00346543211019105`).

So the design space is not discovery-versus-telling. It is: **attempt → guidance during → explicit
consolidation after.** Guidance during inquiry is what makes inquiry work: Lazonder & Harmsen 2016,
72 studies, guidance d = 0.50 on outcomes, 0.66 on activities, 0.71 on performance success
(`10.3102/0034654315627366`); Furtak et al. 2012, 37 studies, overall d = 0.50 with teacher-led
conditions about 0.40 larger than student-led (`10.3102/0034654312457206`).

## The four numbers that govern a session

| Question | Answer | Source |
|---|---|---|
| How much does a tutor add? | d = 0.79 human, 0.76 ITS — not the "2 sigma" folklore | VanLehn 2011 `10.1080/00461520.2011.611369` |
| Does answering for them teach? | GPT-4 as a crutch: +48% during use, −17% after removal; guarded tutor removed the harm | Bastani 2025 `10.1073/pnas.2422633122` |
| Should scaffolds stay? | No: supports that help novices lose effect and can harm experts | Kalyuga 2003 `10.1207/s15326985ep3801_4` |
| Is feeling learned a signal? | No: active students learned more and felt they learned less | Deslauriers 2019 `10.1073/pnas.1821936116` |

## What the learner must do, not watch

- **Self-explain**: prompted eighth-graders gained more from the same text than rereaders; high
  explainers gained most (`10.1016/0364-0213(94)90016-7`).
- **Retrieve**: repeated testing produced large delayed-recall gains where repeated study produced
  none, and students predicted the reverse (`10.1126/science.1152408`).
- **Take turns teaching**: reciprocal teaching — summarize, question, clarify, predict — produced
  large, maintained, transferable comprehension gains (`10.1207/s1532690xci0102_1`).
- **Choose**: competence, autonomy and relatedness are the conditions for intrinsic motivation, so
  a mentee who never chooses the next step is being trained to wait for instructions
  (`10.1207/s15327965pli1104_01`).

## Protocol (implemented in `skills/mentor/SKILL.md`)

1. Contract: what they will do alone, and the observable that proves it.
2. Their attempt + a confidence number before any teaching.
3. Diagnose the error class (missing fact / wrong model / no strategy / execution / metacognitive /
   help-avoidance) and choose the matching question.
4. One question per turn, five rungs: restate → strategy → commit+predict → sub-step → contrast.
5. Facts may be given; solutions may not. Worked examples of a *different* instance are the
   escalation, never the patch.
6. Struggle budget: three probes without movement ⇒ change the representation, not the answer.
7. Fade scaffolds on unscaffolded success, not on a timer.
8. Consolidate: state the principle, compare failed and correct routes, one closed-book retrieval,
   one transfer item of their choosing.

Mechanised guard: `bin/pi-mentor check LOG` lints a `S:`/`M:`/`A:` transcript for answer leaks
(solution-shaped mentor turn before the first attempt, leak phrases, mentor dominating the talk).
It flags; a human decides.

## Falsifier and PDSA

- Falsifier: five mentored sessions whose logs pass `pi-mentor check` yet whose mentee still cannot
  perform the contracted task alone ⇒ the protocol, not the learner, is wrong; move to
  worked-example-first (Alfieri's enhanced-discovery arm) and re-measure.
- Metric: unscaffolded success rate + calibration error (|confidence − outcome|), per session.
- Loop: `bin/pi-mentor check` is the Study step; Act changes the starting rung or the budget, never
  the person.

## Method note

OpenAlex title/abstract search plus DOI lookup, 2026-12-10; every number above is quoted from the
paper's abstract as returned by OpenAlex, every DOI resolves. Known gap: Wood, Bruner & Ross 1976
(`10.1111/j.1469-7610.1976.tb00381.x`) is cited for the six scaffolding functions but OpenAlex's
record for it carries a mismatched Spanish abstract, so only the title and citation count were
used. Bloom's "2 sigma" is deliberately not cited: VanLehn's measured 0.79 is what the literature
supports.
