# 2026-12-15 — episode: the arm can only fill if the logger asks for it

Row `creative-daily` due 2026-12-15 17:33Z, worked in the dispatch session opened for it.
Journal rows: `mind/journal.jsonl` (curiosity + creativity, 2026-12-15). Ship: `579d99a`
(~/.pi/agent), tests green.

## Curiosity (2 questions, 1 flip)

**Q1 (p=0.50) Does `pi-mind log curiosity` validate an episode at all — resolve rate, band,
control arm?** No. `cmd_log` required only `--task`; the 6/4 floors, the baseline gate and the
`--implemented` evidence gate apply to creativity only. So an episode with zero answers, or with
every prior inside 0.2–0.8, logged silently, and E1's control arm was asked for by a line in
`score` and nothing else. Measured state of the arm: 7 out-of-band questions in 27 episodes
(26%) against the 50% floor the score note names.

**Q2 (p=0.90, out-of-band control) Is the journal path overridable so a log-time gate can be
tested without touching the live log?** Yes — `PI_MIND_DIR` (`bin/pi-mind:33`), already used by
`tests/pi-mind.sh`. That is what made the gate testable and also what pays today's control arm:
a cheap lookup, prior deliberately out-of-band.

## Creativity — problem and default

Problem: E1's band-vs-out-of-band contrast has one side. The arm was 26% of episodes because the
only mechanism asking for a control question was a note printed after the fact.

Default (the careful engineer): **refuse any curiosity episode that contains no out-of-band
question, unconditionally** — symmetric with the creativity floors, simple to explain.

Hard: the live journal keeps resolving; `tests/pi-mind.sh` stays green; no past row is rewritten.
Soft: the score note stays one line, and an honest day with no lookup available is still loggable.

Seven variants, seven operators, screened:

- v1 compose — gate only while the rolling arm is short, and borrow the creativity floors'
  `--allow-thin` escape so a genuinely control-less day is recorded, not dropped. **Selected,
  shipped.** (Conditional: it stops firing once the arm reaches 50%, so it cannot become a tax.)
- v2 invert — the default: mandatory out-of-band question every episode, no escape. **Killed:**
  drops honest episodes on days whose only questions are genuine uncertainty.
- v3 subtract — leave the log alone; keep the score note as the only enforcement. **Killed:**
  that is the mechanism that produced 26% over 27 episodes.
- v4 transpose — auto-generate the control question by running a cheap probe at log time.
  **Killed:** the tool would invent questions, and an invented lookup is not curiosity.
- v5 eliminate — require an explicit `--control` flag per episode. **Killed:** a flag is not a
  question; it would pass with an empty arm.
- v6 exaggerate — double-weight out-of-band questions inside `gap_band`. **Killed:** rewards the
  label, not the measurement, and moves the metric away from E1's protocol.
- v7 relocate — replay old unresolved questions as today's out-of-band lookups. Feasible, unshipped:
  needs a curated backlog and is the next slice if the gate alone does not lift the arm by 2027-01-15.

## Ship and its falsifier

`579d99a`: `cmd_log` refuses a curiosity episode that adds no out-of-band question while the
rolling ratio is below 50%, naming the ratio and the escape. Three new pins in
`tests/pi-mind.sh` (refusal, a paying lookup logs, `--allow-thin` logs), full file green.
Falsifier: if the arm ratio is not >= 50% on 2027-01-15, the gate did not change logging
behaviour and v7 owns the row.
