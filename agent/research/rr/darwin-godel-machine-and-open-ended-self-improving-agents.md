# Darwin Godel Machine and open-ended self-improving agents

status: done
date: 2026-12-21
method: seeds -> hops -> primary sources; every claim carries an id

Frame (round 0): the decision this can flip is *how `selfimprove/` picks the next candidate* — today a
candidate is judged alone against base and a worse one is discarded; DGM's claim is that keeping worse
intermediate variants is what buys the later gain. The number that would flip it: any two-step chain in
`selfimprove/ledger.jsonl` where step 1 scores below base and step 2 scores above it.

## Research
- `arXiv-2505.22954v3` DGM ("Darwin Godel Machine: Open-Ended Evolution of Self-Improving Agents",
  Zhang/Hu/Lu Lange, Sakana/UBC, v3 2026-03-12) — an archive of self-modified coding agents, each
  variant evaluated empirically, parents sampled from the archive; SWE-bench 20.0% -> 50.0% and
  Polyglot 14.2% -> 30.7% over the run — the numbers are the transferable part: a *fixed* model plus a
  *mutating* harness, scored by a benchmark, not by a model's self-report.
- `arXiv-2505.22954v3` self-modifications named in the abstract — better code editing tools,
  long-context window management, peer-review mechanisms — i.e. the mutations are harness prose and
  tooling, exactly what `selfimprove/arms/*.md` mutates here.
- `HN-44135369` (sakana.ai/dgm, 2025-05) — the practitioner reading: "AI that improves itself by
  rewriting its own code", the safety framing (sandbox, no self-deployment) is in the title of the
  discourse before the paper's.

- `Sakana-DGM` (sakana.ai/dgm) — the mutation is to its own tool definitions, not its weights: the frozen model is the constant and the harness is the variable, which is precisely the `selfimprove/arms/*.md` axis here.
- `arXiv-2505.22954v3` the archive rule: a variant is kept even when it scores below its parent, because later mutations can build out of it — the anti-hill-climb claim, and the only one worth copying.
- `arXiv-2505.22954v3` safety framing — sandboxed execution, no deployment of a self-generated variant, human-set verification — matches `selfimprove/gate.py` refusing to edit itself and `pi-delegate` refusing `local/*` autoparenting.

## Tangential (2x)
- tangential: archive sampling by score **and** novelty (clade/lineage diversity) as the selection rule — from darwin-godel-machine-and-open-ended-self-improving-agents — could replace the "always parent on base" default in `selfimprove/propose.py`, which is the difference between hill-climbing and open-ended search.
- tangential: empirical validation as the only fitness signal (no model self-judgement) — from darwin-godel-machine-and-open-ended-self-improving-agents — could shrink `selfimprove/judge_calib.py`'s role; a judge that agrees with the verifier is redundant, one that disagrees is a liability.
- tangential: mutation operators as a named, versioned library (DGM's are fixed and hand-written) — from darwin-godel-machine-and-open-ended-self-improving-agents — could give `pi-mind`/`skills/creativity` a concrete operator registry instead of six prose operators.
- tangential: sandbox + no-self-deploy as a hard boundary — from darwin-godel-machine-and-open-ended-self-improving-agents — `selfimprove/gate.py` already refuses to edit itself; this makes that a stated invariant rather than a habit.

## Systems impact
- `selfimprove/propose.py` — change — evidence `arXiv-2505.22954v3` — parent selection from the ledger archive (score + lineage distance) instead of base-only; expected effect: a rejected-but-close variant stays a parent candidate.
- `selfimprove/ledger.jsonl` — change — evidence `arXiv-2505.22954v3` — every arm already logs `parent` and `pass_rate`, so the archive exists; what is missing is a reader that ranks it.
- `skills/creativity` — change — evidence `arXiv-2505.22954v3` — name the operators as a registry (the four named operators become the mutation set the archive samples over).
- `bin/pi-research` — change — evidence `arXiv-2505.22954v3` — the gate could require the digest's frame line to name a `selfimprove/` arm, so research cannot end without a lineage handle.

## Loops
- loop: archive-parenting — metric: count of ledger rows whose `parent` is a non-base, non-best arm (0 today) — falsifier: two-step chains stay at 0 over two months of accepts, meaning hill-climbing already covers the reachable space here — guard: `sh tests/selfimprove-archive.sh` — probe: none, a lineage count is a report, not a pass/fail claim — cadence: research-to-ship row (7d), counting non-base parents in `selfimprove/ledger.jsonl`.
- loop: archive coverage — metric: distinct `arm` values in `selfimprove/ledger.jsonl` vs distinct `parent` values (today: many arms, all parents null or base) — falsifier: parents stay base-only after the change lands — guard: `python3 -c` count in the same test — probe: none — a lineage count is a report — cadence: research-to-ship row (7d).

## Debate
- FOR: the archive is the one mechanism that separates DGM's measured 2.5x SWE-bench gain from a
  hill-climb, and this tree already records every arm with `parent` + `pass_rate`, so the change is a
  reader over existing data, not new instrumentation.
- AGAINST: a 3-task suite with a pass/fail gate has almost no gradient between arms; DGM's archive
  works because its fitness is a 500-task benchmark with partial scores, and sampling a near-miss here
  may just re-run the same 3 tasks. The cost is a full suite run per sampled parent (~110 s at reps=3).
- decision: supersede the base-only default *conditionally* — adopt archive parenting only when the
  suite reports partial credit (per-task, not just totals), because the ledger already stores `n` and
  `passed`, so partial credit exists; measure before making it the default.

## Test
- red: `selfimprove/ledger.jsonl` has 0 rows whose `parent` is a non-null arm id — green:
  `python3 - <<'EOF'` counting rows with a non-null parent that is not "base" — output: 0 (today).
- tester: verifier — technique: oracle (does the ledger's parent field name an arm that exists in
  `selfimprove/arms/`?)

## Implementation
- path: `research/rr/darwin-godel-machine-and-open-ended-self-improving-agents.md` — check:
  `bin/pi-research check` — status: done
- path: `selfimprove/archive.py` (reader + parent selection) and `selfimprove/run.py` (records
  per-task `credit`) — check: `sh tests/selfimprove-archive.sh` — status: shipped (task #1082,
  2026-12-21). The reader refuses (exit 2) until a ledger row carries per-task credit, so the base
  default is superseded only by measurement, not by the digest's preference.
- path: `selfimprove/propose.py --parent archive` (the proposal extends the sampled arm, not
  base) — check: `sh tests/selfimprove-archive.sh` — status: shipped (task #1082).
