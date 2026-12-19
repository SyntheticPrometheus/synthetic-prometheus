# AI subagent playtesters: entertainment feedback that is allowed to move the design

status: done
date: 2026-11-25
id: ai-subagent-playtesters
metric: "blind A/B panel (4 personas, choice-poor control) gap >= +0.75 engagement on 1-5 and >=3/4 prefer the live build; node design/audience.mjs score --check"
falsifier: "if the panel prefers the choice-poor control, or the gap collapses below 0.75 with no change to the build, the ratings are a text-salience artefact and may not be cited as a design reason"

## 1. Decision this flips

Whether the GROVE daily loop measures *entertainment* with four subagent player
personas (blind A/B against a choice-poor control) or keeps trusting `fun.mjs`'s
policy sweep alone. The number that decides it: the blind engagement gap between
the real build and a control that removes one decision — needed `>= +0.75` on a 1–5
scale with `>= 3/4` raters on the right side, measured, not assumed.

## Research

- `10.18653/v1/2026.acl-long.850` (MeepleLM, ACL 2026) — a virtual playtester that
  distils **distinct personas** and reasons through MDA beats GPT-5.1 and Gemini 3 Pro
  on designer-rated usefulness (70% preference). Read: heterogeneity is the part that
  works; one "average player" model is the failure case.
- `10.18653/v1/2026.acl-long.2192` (*Lost in Simulation*, ACL 2026, 65 cites) — LLM
  simulated users are **unreliable absolute proxies**: success rates differ by up to
  9 points across models, and simulators systematically *overestimate* moderately
  hard tasks and *underestimate* hard ones, with worse calibration for non-standard
  English. Read: never ask a simulated player "is this fun?" and quote the number.
- `arxiv.org/abs/2410.02829` — LLMs are not human-level *players* but are usable
  *testers*: they measure **difficulty**, because difficulty has an observable
  (can the level be completed) and enjoyment does not.
- `10.1145/3696630.3728700` (Lap, 2025) — LLM playtesting bought **code coverage and
  crashes**, not experience. Read: the defensible use of an LLM in the loop is as a
  *fault finder with a behavioural oracle*, and experience claims need a design that
  makes the judgement checkable.
- `10.1073/pnas.0403723101` (Hong & Page 2004) + `10.1126/science.1193147` (Woolley
  2010) + `10.1109/TSE.1986.6312924` (Knight & Leveson 1986) — diversity helps only
  when heuristics differ; group performance loads on equal airtime, not member IQ;
  independently built versions from one spec fail **coincidentally**. Read (from
  `research/tester-diversity.md`): four raters that share a prompt, a model and a
  reading of the spec are one rater at four prices.
- `research/rr/incremental-tree-game.md` GAPS — "No human playtest yet (the
  falsifier is unrun)". This run runs it with the only players available.

Conclusion that changed the plan: **the panel is a differential instrument, never an
absolute one.** A rating is admissible only as "this build beat that build, blind,
with this control", and the control has to be a real build, not an assumed baseline.

## 3. The instrument, as shipped

`design/transcript.mjs` plays the game at human cadence (a look every ~1.5 s,
lognormal) and prints only the page: sap, income, owned tree, next buys, seed shop,
and whether a Harvest is ready and for how much. Two variants differ in exactly one
decision: `live` lets the player choose the Harvest moment, `dead` Harvests for them
the instant it is legal — so the only decision left is shopping. `--narrative off`
removes the action log, which is the cue-blind arm.

`design/audience.mjs` packs A/B (counterbalanced, `--flip`), scores panel JSON
against the pack key, and gates on pre-registered rules written in
`design/audience/RUBRIC.md` **before** the run: `>= 3/4` prefer live, mean engagement
gap `>= 0.75`, and no rater whose words contradict its own series by more than 1.0.
`selftest` proves the gate rejects a 5/5 yes-man panel (exit 1) and accepts a panel
that reads (exit 0) — a guard that cannot fail is decoration.

## 4. Measured (2026-11-25, real dispatches)

| arm | raters | prefer live | gap | ENT | verdict |
|---|---|---|---|---|---|
| actions shown, hold 5, 10 min | 4 personas | 4/4 | +1.13 | 0.281 | VALID |
| screen only (cue-blind) | same 4 | 4/4 | +0.95 | 0.237 | VALID |

Removing the action narrative costs 16% of the gap: the signal is mostly in the
screen, which is the one thing the strongest AGAINST case doubted. Each rater's
`wanted` line named a concrete minute: the tree is wiped every ~40 s at hold 5
(known), the Harvest threshold recedes faster than income (known), the page never
shows **what a Harvest pays** next to its threshold (new — a UI defect `fun.mjs`
cannot ask for).

## Tangential (2x)

- `bin/pi-audience` for non-game artifacts (a web page, a CLI, a pi-text message) — from ai-subagent-playtesters — if the blind A/B plus control shape is generic, it becomes a tool beside `pi-publish`, so a page or a text is reviewed by raters before it ships instead of after; what it would create: one tool, not a game-only script.
- a measured rater-persona library (taste vectors distilled from reviews, not adjectives) — from ai-subagent-playtesters — MeepleLM distils personas from 150K reviews while these four are hand-written, so the next hop decides whether four hand personas predict anything; what it would replace: the three-bot tester panel in the daily loop.

## Systems impact

- `~/Projects/overfit/design/transcript.mjs` — create — `10.18653/v1/2026.acl-long.2192`
  — makes the rater's input a screen, not a source tree.
- `~/Projects/overfit/design/audience.mjs` — create — same — the gate, the
  counterbalance and the negative control.
- `~/Projects/overfit/design/audience/RUBRIC.md` + `RESULT-2026-11-25.md` — create —
  `10.18653/v1/2026.acl-long.850` — pre-registered rules and the measured run.
- `~/Projects/overfit/design/PLAN.md`, `design/DAILY.md` — change — `10.18653/v1/2026.acl-long.2192`
  — the daily loop reports the panel for feel changes, and may not veto `fun.mjs`.
- `~/.pi/agent/skills/research-to-ship/SKILL.md` — change — `10.18653/v1/2026.acl-long.2192`
  — one line: an AI audience ranks artifacts, never scores them absolutely (the rule
  every future run reads, so the next panel is not invented again).

## Loops

- loop: grove-audience — metric: blind engagement gap plus `wanted`/boring minutes, `node design/audience.mjs score design/audience/pack*/panel-*.json --check` — falsifier: a panel that prefers the `dead` control, or a gap < 0.75 on two consecutive builds, invalidates the instrument until the control changes — guard: `design/audience.mjs selftest` rejects a yes-man panel — cadence: weekly `grove-audience` agenda `session:` row, plus any day a change claims to move feel — probe: `cd $HOME/Projects/overfit && node design/audience.mjs selftest`

The rule for "lots of other things": an AI audience may **rank** two artifacts and
name the minute/step where it lost interest; it may never supply an absolute
enjoyment score, and it never gets to veto a deterministic metric. Give it a control
that removes the thing you think is the value, counterbalance the order, and reject
the panel when it cannot tell them apart.

## Debate

FOR: `fun.mjs` cannot see the page, and the panel found a new defect (no Harvest
value shown next to its threshold) plus 4/4 separation; number: gap +1.13, ENT 0.281.

AGAINST: four raters all cited the auto-reset phrasing, so the panel may be scoring a
text cue; a strawman control can pass a build with 900 s of dead air; and a real QoL
feature (optional auto-harvest) would *shrink* the gap and fail the gate. Numbers:
~$0.05–0.10 and 1–3.5 min per run vs $0 for `fun.mjs`.

decision: keep — demoted to diagnostic — because the cue-blind arm still gives
4/4 at +0.95, so the cue explains 16% and not the result; and because the AGAINST
case is right that a gate on a strawman can block a good QoL change. The panel is
required to be *reported* for feel changes, and its `wanted` lines feed the design
log; it may not veto a change that improves the deterministic instruments.

## Test

- red: today `design/audience.mjs selftest` did not exist, so a panel that calls
  both builds 5/5 was accepted as a measurement — green: the gate exits 1 on the
  yes-man panel and 0 on the reader panel (`PASS  the gate accepts a panel that
  reads and rejects one that flatters`); the first run's `--check` printed
  `VERDICT: panel VALID` at gap +1.13 and +0.95 cue-blind.
- tester: worker — technique: oracle (does the rater's own series
  match its verdict) and state (counterbalanced packs, identical minutes 1–4 in
  both arms, which the raters themselves flagged as non-discriminating).

## Implementation

- path: `~/Projects/overfit/design/audience.mjs` — check:
  `node design/audience.mjs selftest && node design/audience.mjs score
  design/audience/pack*/panel-*.json --check` — status: done
- path: `~/Projects/overfit/design/transcript.mjs` — check:
  `node design/transcript.mjs --variant dead --minutes 10` — status: done
- path: `~/Projects/overfit/design/PLAN.md` and `design/DAILY.md` — check:
  `grep -n 3b design/PLAN.md` — status: done

GAPS: no human in the loop yet, so "the panel tracks real players" is still a
hypothesis with a dated falsifier (one human playtest disagreeing with a 4/4 panel);
cost per run is estimated from the two runs, not measured from a billing API.
