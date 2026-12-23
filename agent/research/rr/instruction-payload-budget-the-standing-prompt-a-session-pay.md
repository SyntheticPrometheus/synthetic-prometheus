# the standing instruction payload: 11,695 tokens no session chose

status: done
date: 2026-12-22
method: measurement-first (the finding is arithmetic over this tree, each figure carries an id)

## Research
- `RR-nanolize` (research/rr/nanolize-agent-written-code-bloat-is-measurable.md, tangential #1) named the
  question and left it unshipped: "write-efficiency of the harness prompt itself (AGENTS.md 30,648 bytes
  always loaded) — could shrink the one file every session pays for; metric is the first-request prompt
  size". This run is that hop, measured.
- `RR-icm` (research/rr/icm-architect-folder-structure-as-agent-architecture.md, invariant 7 "load only what
  the step needs") fixes the ceiling for a step's whole context at about **8,000 tokens**; `bin/pi-skill-budget`
  already enforces it for an *invoked* SKILL.md and for nothing else.
- `LOCAL-agents` `wc -c AGENTS.md` = 32,247 bytes → **8,061 tok** on the 4-bytes-per-token instrument
  `pi-skill-budget` states. It is loaded on every session, every subagent and every `pi-delegate` child.
- `LOCAL-index` the system prompt's skill index renders one `name`+`description` pair per SKILL.md: 37 files
  (28 under `skills/`, 9 under `vendor/*/skills/`) = **3,634 tok** before the `local-models` trim, 3,266 after.
- `LOCAL-total` AGENTS.md + index = **11,695 tok** → 11,327 after the trim: the fixed payload is **1.46×
  ICM's entire step budget** before a skill, a file or a task is read.
- `LOCAL-tools` the declared tool schemas are a separate 5,279 chars (~1.3 k tok) owned by
  `pi-preflight tool-schema` (task #263) — not re-measured here, and not counted in the 11.3 k.
- `LOCAL-gap` before this run, no tool measured AGENTS.md or the index: `bin/pi-skill-budget` measured the
  invoked skill, `bin/pi-local-ctx` the local-rail prompt, `pi-preflight tool-schema` the tools. The one
  always-loaded file grew by appended sections with no instrument at all.

## Tangential (2x)
- tangential: description-as-router — from instruction-payload-budget — the 37 descriptions are a *routing*
  index, so their length trades recall for tokens; metric would be `intent/eval.py --gate` accuracy at a
  shorter index, which is the only evidence that a trim is free.
- tangential: AGENTS.md section paging — from this digest — move `Host and independence`, `PDSA` and
  `Publishing` behind a reference file a session reads on demand; metric is the 8,061-token AGENTS.md figure
  and the risk is a rule that stops being loaded.
- tangential: vendor skill index pruning — from this digest — 9 vendored skills cost index tokens and are
  invoked rarely; metric is `pi-skill-budget`/index split and the cost is a skill nobody finds.
- tangential: per-child payload — from `RR-delegation` policy — a subagent pays the same 11.3 k; metric is
  delegate child prompt tokens, which nothing currently logs.

## Systems impact
- `bin/pi-instruction-cost` — create — evidence `LOCAL-agents`, `LOCAL-index`, `LOCAL-gap` — the missing
  instrument: prints AGENTS.md, the index, the total, and ratchets against a baseline.
- `tests/instruction-baseline.json` — create — evidence `LOCAL-total` — the ratchet: 11,327 may fall, never rise.
- `tests/pi-instruction-cost.sh` — create — evidence `LOCAL-total` — pins the ratchet firing, vendor counting,
  and json==text.
- `skills/local-models/SKILL.md` + `skills/{reboot,creativity,percolation}/SKILL.md` — change — evidence
  `LOCAL-index` — description detail moved to the bodies: 3,634 → 3,266 tok per prompt (−368).
- `AGENTS.md` — change (deferred, task) — evidence `LOCAL-agents` — 8,061 tok is 71% of the payload; a cut here
  is the largest lever and the one rule set I will not shrink inside a 15-minute pass.
- `MAP.md` — change — evidence `LOCAL-gap` — a new `bin/` tool must be indexed (`pi-map --check`).

## Loops
- loop: instruction-payload — metric: `bin/pi-instruction-cost --json` total = 11,327 tok today — falsifier: total stays <= 11,327 across two months while new tools and skills land, which would mean the payload is not accumulating — guard: `bin/pi-instruction-cost --check` (exit 1 on a rise over tests/instruction-baseline.json) — probe: none, a ratchet is a comparison and the guard already exits 1 — cadence: weekly `instruction-cost` agenda row
- loop: description-trim-cost — metric: `intent/eval.py` accuracy at the trimmed index — falsifier: accuracy falls below the baseline, so a description trim bought tokens with routing errors — guard: `pi-agenda lint` re-runs the gate on the open task — probe: none, the eval is its own instrument — cadence: none

## Debate
- FOR: 8,061 tokens of AGENTS.md plus 3,266 of index is spent by every session, every subagent and every
  delegate child before any work; the 4-skill trim already measured −368 tok with no rule removed, and a
  section-paging cut of the three largest AGENTS.md sections is worth an estimated 2,500 tok (the three
  sections are 11,112 bytes), a 22% cut of the whole payload, for zero behavioural loss *if* the paged file
  is still read when the section applies.
- AGAINST: AGENTS.md is the conduct register — the no-decisions rule, the lease rule and the text protocol
  are the rules whose absence caused paid incidents; paging them converts a guaranteed load into a
  conditional one, and the failure mode (a rule that silently stopped applying) is invisible to every test
  this tree has, while the cost it saves is a *cached* prefill, not a per-turn bill.
- measured after the debate: the index trim cost 0 rules and measured −368 tok (3.2%); the AGENTS.md cut is
  the 71% lever but its failure mode has no oracle, so it needs a check that a paged rule is still present
  in the prompt budget, which is a second tool.
- decision: keep the instrument and the description trim, supersede nothing yet — because the measured 368
  tok is real and reversible while the 2,500-tok AGENTS.md cut has no oracle; the number that decided it is
  11,327 against 8,000 (the payload is over budget either way, so the *instrument* is the thing that was
  missing).

## Test
- red: `bin/pi-instruction-cost` did not exist (command not found) and the 11,695 figure had no command.
- green: `sh tests/pi-instruction-cost.sh` → 7 `ok` lines + `all instruction-cost pins pass`;
  `bin/pi-tool check pi-instruction-cost` → `ok pi-instruction-cost` (run twice, identical);
  `bin/pi-instruction-cost --check` → rc 0 at baseline 11,327; `--budget 8000` → rc 1 naming 3,327 over.
- false green caught and fixed: the first ratchet fixture copied the real baseline, so "a small tree passes"
  passed because the baseline was 11,695 and the fixture was 30 tok — the ratchet was never exercised. The
  tool gained `--baseline FILE` and the test now feeds it 1 tok (exit 1, "OVER by") and 100,000 (exit 0).
- tester: self — technique: boundary (ratchet equal/over, empty index, vendor-only tree, json vs text)

## Implementation
- path: `bin/pi-instruction-cost` — check: `bin/pi-instruction-cost --check` → `11327  TOTAL tok  … baseline 11327  ok` — status: done
- path: `tests/pi-instruction-cost.sh` — check: `sh tests/pi-instruction-cost.sh` → all pins pass — status: done
- path: `tests/instruction-baseline.json` — check: `bin/pi-instruction-cost --check` → rc 0 — status: done
- path: `skills/local-models/SKILL.md` (+ reboot, creativity, percolation) — check: `bin/pi-instruction-cost | sed -n 2p` → `3266  skill index` — status: done
- path: `AGENTS.md` section paging (8,061 tok) — check: not started — status: deferred to task
