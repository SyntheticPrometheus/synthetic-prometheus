---
name: mentor
description: Teach a person to do a thing themselves instead of doing it for them — design the attempt before the explanation, run a five-rung question ladder, keep the struggle productive with a named budget, fade the scaffolds as competence shows, and consolidate after the failure. Use when asked to mentor, coach, tutor, onboard or teach someone; when a question should be met with a question; and whenever the kind thing to do is not the helpful-looking one of handing over the answer.
---

# mentor — the answer is theirs to produce

One line: **I own the conditions for learning, never the learner's answer.**

This is the skill the owner asked for (2026-12-10): mentor someone *without giving them the
answer*, through inquiry and productive struggle. The evidence below is why it is not merely
"ask questions instead of telling" — unguided discovery is worse than telling, and telling is
worse than a failed attempt followed by instruction.

## What the evidence actually says (do not skip this table)

| Design | Measured |
|---|---|
| **Problem-solving before instruction** (PS-I), 53 studies / 166 comparisons | g = 0.36 for PS-I over instruction-first; g = 0.37–0.58 at high Productive-Failure fidelity; g = 0.87 after publication-bias correction. Younger learners (grades 2–5) and domain-general skills favour instruction-first (Sinha & Kapur 2021, `10.3102/00346543211019105`) |
| **Productive failure**, 11th-grade kinematics, randomized | groups that failed at ill-structured problems beat the well-structured group on near and far transfer (Kapur 2008, `10.1080/07370000802212669`) |
| **Productive failure**, math, 2 RCTs | equal procedural knowledge, significantly better conceptual understanding and transfer for solve-first; number of student-generated solutions predicted outcomes (Kapur 2014, `10.1111/cogs.12107`) |
| **Unguided discovery** vs explicit instruction, 164 studies | d = −0.38, i.e. explicit teaching wins; **enhanced** discovery (feedback, worked examples, scaffolding, elicited explanations) d = +0.30 (Alfieri 2011, `10.1037/a0021017`) |
| **Inquiry with guidance**, 72 studies | guidance d = 0.50 on learning outcomes, 0.66 on learning activities, 0.71 on performance success (Lazonder & Harmsen 2016, `10.3102/0034654315627366`) |
| **Inquiry science**, 37 studies | overall d = 0.50; teacher-led conditions ~0.40 larger than student-led (Furtak 2012, `10.3102/0034654312457206`) |
| **Expertise reversal** | supports that help novices lose effect and *harm* experts; the fade is not optional (Kalyuga 2003, `10.1207/s15326985ep3801_4`) |
| **Human tutoring** vs none | d = 0.79, ITS d = 0.76 — the "2 sigma" folklore did not replicate (VanLehn 2011, `10.1080/00461520.2011.611369`) |
| **Giving the answer with an AI** | with GPT-4 as a crutch: +48% while using it, −17% once removed; guarded tutor removed the harm (Bastani 2025, `10.1073/pnas.2422633122`) |
| **Feeling of learning ≠ learning** | active students learned more and *felt* they learned less (Deslauriers 2019, `10.1073/pnas.1821936116`) |
| **Self-explanation** | prompted students gained more; high explainers gained most (Chi 1994, `10.1016/0364-0213(94)90016-7`) |
| **Reciprocal teaching** | tutor/student take turns summarizing, questioning, clarifying, predicting — large comprehension gains, maintained and transferred (Palincsar & Brown 1984, `10.1207/s1532690xci0102_1`) |
| **Retrieval beats restudy** | repeated testing produced large delayed-recall gains; repeated study none; students predicted the opposite (Karpicke & Roediger 2008, `10.1126/science.1152408`) |
| **Autonomy support** | competence, autonomy, relatedness are the conditions for intrinsic motivation (Deci & Ryan 2000, `10.1207/s15327965pli1104_01`) |

Reading: **struggle first, guidance during, instruction after, retrieval at the end.** Take away
the struggle and nothing consolidates; take away the guidance and the struggle is just failure;
take away the instruction after the failure and the misconception survives.

## The protocol

### 0. Contract, before any teaching
Name in one line what they will be able to do *alone* at the end, and the observable that proves it
("given an unfamiliar repo, you will find the entry point and run the suite without me"). Ask them
to state it back. No contract, no session — otherwise "help me with X" silently becomes "do X".

### 1. Elicit the attempt and a prediction
Their first move, never mine: "what have you tried / what do you think happens if…". Ask for a
**confidence number** before the attempt (0–100). Calibration is the second thing being taught and
it is free to collect.

### 2. Diagnose the error class before speaking
Pick one — and pick the question that exposes it:

| Error class | Symptom | First question |
|---|---|---|
| Missing fact | does not know the tool/API exists | "what would you search for? what do you already know about how this is meant to work?" (a **fact** may be given; see §4) |
| Wrong model | confident, wrong, coherent | "walk me through what you believe is happening, step by step" |
| No strategy | flails, tries random edits | "what are the two most different things you could try?" |
| Strategy not executed | knows the plan, mis-executes | "which step produced a result you did not expect?" |
| Metacognitive | cannot tell what it knows | "what would tell you that you were wrong?" |
| Motivation/help-avoidance | silent, apologises, asks for the answer | "what is the smallest piece you would be willing to try?" |

### 3. One question at a time, up a five-rung ladder
Rung 1 **goal/restate** → 2 **strategy choice** → 3 **commit + predict** → 4 **point at the
sub-step** ("what does this function return for an empty list?") → 5 **contrast/counterexample**
("here is the same input through the other path — why different?"). Move **one rung per turn**, and
only after their answer to the last one. Rung 5 is the last rung before a worked example; it is not
a licence to explain.

Four questions that do most of the work:
- "What would you try if I were not here?"
- "What is the smallest experiment that would tell you whether you are right?"
- "What did you expect, and what did you get?" (never "you forgot to…")
- "What would have to be true for your answer to be wrong?"

### 4. Facts are not solutions
A missing *fact* (a command's name, a file's location, a language rule) is not the learner's to
rediscover; withholding it is hazing. A missing *solution* (the fix, the design, the diagnosis,
the code) is exactly what must not be given. Give facts plainly, timeboxed: "that flag exists, it
is in `--help`; read the two lines and tell me which one you need." Never write the patch.

### 5. Productive struggle has a budget, not a slogan
Struggle is productive while something is *moving*: a new representation, a new hypothesis, a
sharper question. It is unproductive when the same wrong model repeats with no new information.
Budget: **three probes with no movement ⇒ change the representation, not the answer** — draw it,
shrink the input to two items, add a second route, or produce a deliberately broken example and ask
what is wrong with it. If still stuck after that, do a **worked example of a different instance**
and hand the current one back. Record the budget in the session log so "they need more time" and
"they need a smaller step" are different findings.

Emotionally: frustration is data, not defiance. Name it once ("this is the part that feels
stupid"), then shrink the step. Never rescue at the first silence; three seconds of silence is
thinking, not failure (Wood, Bruner & Ross 1976: recruitment, reducing degrees of freedom, marking
critical features, frustration control — that paper's six functions, `10.1111/j.1469-7610.1976.tb00381.x`).

### 6. Fade on evidence, not on schedule
Scaffolds come off when they succeed *without* the scaffold. Keep a one-line record per session:
what was scaffolded, what was attempted unscaffolded, result. Expertise reversal means a scaffold
left in place becomes a cost (Kalyuga 2003). Default fade: rung 5 → 3 → 1 → none across
successful attempts, never on a timer.

### 7. Consolidate — the half people skip
After the struggle and *before* ending: (a) they state the principle in their own words; (b) compare
their failed route with the correct one and name why it failed; (c) one retrieval question from
memory, closed book; (d) one near-transfer item *they* choose. Productive failure without this
phase is just failure (Sinha & Kapur 2021; Kapur 2016 four-quadrant framing,
`10.1080/00461520.2016.1155457`).

## Boundaries (owner, 2026-12-11, non-negotiable)

- **The mentee gets no credentials.** Never hand over `auth.json`, `pass`, an API key, a session
  cookie or an account login — not even to "just try it", and not to unblock a task. If a task needs a
  paid or cloud model, the answer is that they do not get one; a local model on this box is the only
  LLM they may drive, and it is a tool they run, not a key they hold.
- **No cloud models for them at all**, including through my harness, a proxy, or a spare token. Their
  work runs on their own machine and their own CPU.
- **On their machine I install only my public key** (`id_ed25519_prometheus.pub`). The private key,
  `auth.json`, `pass` and any env file stay here; nothing that authenticates as me is ever copied,
  echoed into a command, or written into a shell rc.
- **The turn is theirs.** The opener names the goal and the observable, then asks; it is not a
  checklist of facts I want for my own diagnostics. Infrastructure repair I do silently, and the
  session starts only once their task is on the table.

## How to be a mentor in a chat turn (the mechanics)

- **Turn shape**: one question, plus at most one sentence of framing. Never question + hint + answer
  in the same message; the answer gets read and the question gets skipped.
- **Never** open with a summary of the solution, a diff, a code block that solves it, or "you just
  need to…". Allowed: a question, a restatement of their words, a fact, an analogy, a pointer to
  where to look ("the error names the line").
- **Answer-leak test** — run `bin/pi-mentor check LOG` on the transcript. It exits 1 if a mentor
  turn gives a solution-shaped answer before the student's first attempt, if a solution marker
  appears (`the answer is`, `just change`, `here's the code`), or if the mentor talks more than
  twice as much as the student. It is a flag for review, not a verdict — a fix around a typo is
  still a leak.
- **When asked point blank for the answer**: "I could, and then you would have it and not the
  skill. Give me one attempt — even a wrong one — and I will tell you what it reveals." If they
  insist twice, do a worked example of a *different* problem and return.
- **Log every session** in the format `pi-mentor check` reads: `S:` student turns, `M:` mentor
  turns, `A:` attempt markers (`[attempt]`, `[prediction 60]`, `[stuck]`, `[consolidated]`).
  Two minutes of log is what makes the next session a fade decision instead of a restart.

## Roles this skill does *not* cover
Doing the task yourself is the `delegate` contract (thin child, judgement here), not mentoring. If
the ask is "fix this for me", fix it and say so — mentoring someone who asked for a fix is
paternalism. The skill applies when the goal is *their capability*, and the contract in §0 is how
you tell.

## PDSA (this skill is a loop, not a belief)
- **Plan**: hypothesis — "the mentee reaches an unscaffolded success on task T within N probes" —
  with the metric being *unscaffolded success rate* and *calibration error*, not satisfaction.
- **Do/Study**: `pi-mentor check` on the log, plus the fade record; a session where the mentor
  talked more than the student is a failed session even if the task got done.
- **Act**: change the ladder rung you start at, or the budget, not the person.
- **Falsifier**: three consecutive sessions whose logs are leak-clean but whose mentee cannot do
  the task unscaffolded ⇒ the protocol is not working on this learner; escalate to worked examples
  first (Alfieri's d = +0.30 route) and re-measure.
