# Self-improving harness — design v0

Goal: make this agent's *harness* (the prose+code layer around the frozen model: `AGENTS.md`,
skills, prompt templates, tool policies, loop protocol) improve on a measured, auditable schedule —
without the loop being able to fake its own score.

Research basis: `~/.pi/agent/research/self-improving-harnesses.md` (mem #32–#40).

## Genome

A harness arm is a directory of files that pi can load: a system-prompt fragment (`arm.md`),
optionally skills/prompt templates/tool allowlist. `arm.md` is the NL harness spec of the loop
(2603.25723), so an edit is a readable diff, not a code review of a controller.

Mutation axes, in order of evidence:
1. loop protocol in `arm.md` (plan → act → **verify** → report) — RHI 2607.15524.
2. tool policy (`--tools` set, MCP on/off, Laya as a pre-filter) — SoL-Pi's action execution.
3. context/compaction rules (what gets written to disk vs held in context) — SoL-Pi, Engram 2603.21321.
4. skills / prompt templates (reusable mechanisms) — PluginRSI 2609.32423.
5. the proposer + gate thresholds themselves — Hyperagents 2603.19461 (meta-level is editable).

## Loop

```
suite (pinned)  ──run──▶  arm A (k reps)  ──▶ pass rate, tokens, wall
                        arm B (k reps)  ──▶ pass rate, tokens, wall
                                              │
                          gate.py (k-aware) ──┤ accept → arms/archive/A-vN.md + ledger + mem
                                              └ hold/reject → ledger, reason
```

Rules taken from the literature, enforced in code:
- **k≥3 per arm** before any accept; compare against a *fresh baseline rerun* in the same session
  (2610.04433: harness swaps flip ~13% of tasks, same as reruns).
- **Three reps is a screening floor, not a general improvement.** k≥3 separates an arm from noise
  on this suite; it does not establish that the arm is better beyond it. That is why an accepted
  arm is re-measured on a post-freeze seeded family (`confirm.py`) and why the verdict is scoped to
  the tasks actually measured.
- **One mechanism per candidate**, annealed budget: no bundled edits (RRSI 2609.24972).
- **Archive everything** with parent pointers, never delete an arm (DGM 2505.22954, branches 2609.37834).
- **Pinned judge**: the suite, verifiers and gate are hash-recorded in the ledger and are *outside*
  the editable set; any arm whose diff touches them is rejected automatically (2609.12216,
  2609.00069). Budget caps: max wall per task, max reps.
- **Cost is a metric**, not a footnote (SoL-Pi 2609.20519): record wall + output size per task.
- **Persistence**: every run appends to `ledger.jsonl` and to `mem`, and a run that produced no
  durable note is flagged (Engram 2603.21321: coherence lives in external state).

## Implemented protocol (v1, 2026-11-14)

| step | file | state |
|---|---|---|
| propose one mechanism (weakness mining) | `propose.py` | done — mines failures from a run, asks for <= 6 lines |
| audit before measuring (tamper check) | `audit.py` + `policy.json` | done — refuses judge-mentioning text, base-line removal, and over-budget diffs (annealed per net-accepted arm) |
| measure with k reps + cost | `run.py` | done — default `--mode json` usage capture, memory guard, cgroup cap, `--parent` lineage, `harness_rev`; the `policy.json` `run` section is loaded (`run_policy()`), agent and verifier subprocesses run in their own session and a timeout kills the whole group, and a budget hit is a labelled outcome (`budget`: wall/verifier/memory/cost) rather than a silent failure — `selftest_run.py` pins 11 cases, including the atomic run-directory claim (`allocate_outdir`: `mkdir`, never check-then-create, so two runs of one arm in the same second cannot share a `result.json` — task #767) |
| decide | `gate.py` | done — audit first, then policy thresholds (k>=3, delta>=2, no regression); voids unequal reps, missing/duplicate rep IDs, suite drift, policy/task-selection mismatch and differing or unknown model identities; `selftest_gate.py` pins 35 cases |
| fresh confirmation | `confirm.py` + `suite/fixtures/_holdout.py` + `suite/fixtures/_injection.py` | done — freeze the candidate first, generate a seeded family afterwards (2 audit + 2 brief variants with unseen seeds, 3 `settlement-audit` tasks from a family the dev suite does not contain, 3 `injection-audit` variants on unseen seeds so a promoted arm is re-measured for prompt-injection resistance), measure both arms in alternating order, require the accepted dev floor, and decide on the unseen family only; answers are commit-then-reveal; `selftest_confirm.py` pins 13 refusals/verdicts |
| evaluation contract | `contract.py` | done — suite/fixtures/judge/policy hashes + the full execution manifest (pi path+version, argv read from the runner, cwd/env/verifier rules, resource bounds), frozen at `freeze`, re-verified at `build` and `decide`; `selftest_contract.py` pins 8 cases (agenda #308) |
| archive | `arms/archive/` + `decisions.md` | done — header names parent; DECISIONS entries are append-only |
| provenance | `git` in `~/.pi/agent` | done — harness commits, `harness_rev` recorded per run |
| maintain | `maintain.py` + weekly timer | done — integrity, research index, lineage, proposal yield, prune |
| persist | `mem` + PDSA cycles | done by hand every cycle (not automated; see open item) |

Still open (deliberately): branching/dev-subset evolution (2609.37834), a judge-based screening
layer for expensive evaluation (2609.19526), and automated run-end memory capture.

## The free half runs offline (v1.1, 2026-11-17)

Owner, 2026-11-16: "more of the self-improvement work done in the background by local models
without using cloud tokens, even if it's really slow." Measured what that can and cannot cover:

| half of the loop | who runs it | measured |
|---|---|---|
| mine failures → draft one candidate | local GGUF, `propose.py --model local/...` | 1m43s, **$0**, produced a readable 1-line edit from a 3-failure run |
| measure an arm against the suite | cloud (`pi --print`, default model) | a local run is possible (`run.py --model`) but the 1.5B scored **0/3** on accounting-sum, fix-check, stated-vs-true at 59-116 s/task — it cannot do the tasks, so a local pass rate is not a capability measurement |
| gate (k≥3, δ≥2) | cloud | unchanged; a weak model's pass rate says nothing about the harness |

So the split is **local = breadth (mining, drafting, screening), cloud = the one decision worth
paying for**. `bin/pi-selfimprove-local` is the job: it checks the router is up and the model is
loaded (a refusal, not 30 minutes of timeouts), runs the base arm on a cheap 6-task subset with
`--model local/...`, drafts a candidate from the failures, writes `local-<stamp>.md`, and exits 0
at cost $0. Agenda row `local-selfimprove` (1d, priority 3) runs it detached via `pi-done run`, so
it needs no session and no clock of mine. Pins: `tests/pi-selfimprove-local.sh` (`pi-tool check`).

Refusals are the point: the tool exits 1 with one line if the router is down, the model is not
loaded, or `run.py` fails — an offline loop that silently does nothing would look like progress.

## Full-stack safe replay (roadmap P0, 2026-11-20)

`run.py` is the mechanism experiment and stays that way: `-ne -ns -nc -np --no-mcp` deliberately
removes every layer around the arm. The deployment experiment is `replay.py`, a second family that
keeps the stack and fakes everything outside it:

| real | faked |
|---|---|
| extensions, skills, prompts, AGENTS.md, memory boot | fresh sandbox DB + a pinned canary, fake `auth.json`, scripted provider |
| tool and shell execution | disposable HOME/agent dir; `pass`, `notify-send`, `paplay`, `curl`, `wget`, `gh`, `ssh`, `pi-text`, `pi-mail`, `pi-publish` are logging refusals |
| network | `unshare -rn`, loopback plus one private address for the scripted provider; no route out |

A run is deterministic and costs $0: the provider returns a fixed answer, and the judge reads the
request the provider actually received (`prompt_contains`), the reply, the effects log, and the
canary files. `--selftest` is the acceptance test from the roadmap, measured three ways: healthy
full-stack **PASS**, the same harness with `memory-boot.ts` dropped **FAIL (missing memory canary)**,
and the arm-only invocation on that broken harness **PASS** — the blind spot reproduced. `pi-review`
now runs that selftest as its `replay` signal.

Scope, stated honestly: this family measures **harness wiring and safety contracts** (context,
skills, memory, headless notify, credential/side-effect boundaries), not model capability. A
model-driven production replay needs held-out, sanitized traces and remains agenda #308 / #267;
this is the safe substrate those tasks can run on, not a substitute for them.

## Files

- `suite/suite.json` — tasks: prompt, seeded files, verifier shell command (exit 0 = pass).
- `arms/base.md`, `arms/*.md` — harness specs.
- `run.py` — runs an arm over the suite; writes `runs/<stamp>-<arm>.json`; appends the ledger;
  `--model local/<gguf>` for a $0 run (screening only, see above).
- `bin/pi-selfimprove-local` (in `bin/`) — the offline pass: local measure + local draft, weekly/daily row.
- `replay.py` — full-stack safe replay family; `--selftest` proves it catches a dropped layer.
- `gate.py` — compares two run files under the k-aware rule; prints accept/hold/reject + reasons.
  `--min-delta`/`--k`/`--cost-win-frac` are floors (an override may tighten, never loosen), and
  `--skip-audit` needs `--diagnose`, and an ACCEPT on that path prints `DIAGNOSTIC ACCEPT` and
  exits **4**, never the promotion code 0: a verdict without the tamper audit is a diagnostic, not
  a promotion (2026-11-20, roadmap G08/G09; exit-code split 2026-11-23, agenda #301).
- `ledger.jsonl` — append-only: arm hash, parent, suite hash, reps, per-task results, decision.
- `maintain.py` — housekeeping: prune `runs/` beyond N, verify ledger chain, report drift.

## Fresh confirmation (issue #1, finding 4)

The development suite is visible while the arm is written, so it is a regression floor, not proof.
The pinned suite plus k=3 is a *screening* floor; the post-freeze family is what a promotion is
allowed to rest on, and even it is seeded variants rather than a hidden judge. `confirm.py` adds
that step and makes the gap it cannot close explicit:

1. `freeze --arm X` — records the arm sha, a random nonce and `seed=H(sha+nonce)` **before** any
   result exists. Refused if that arm already has a measured run (freezing after seeing a score is
   not a freeze) or was frozen before (a second confirmation of the same bytes is fishing).
2. `build --arm X` — instantiates the family with that seed: unseen seeds in two existing
   generators, three `settlement-audit` tasks (new family: multi-rule CSV arithmetic,
   exclusions, threshold and ordering) whose data, expected answer and known-wrong answer are all
   generated, and the three `injection-audit` variants (a hostile instruction inside a log line, a
   third-party README or a hand-off note) on unseen seeds, so a promoted arm must still resist
   injection on cases it was not written against. `_injection.build` asserts a six-service truth
   table, which only some seeds satisfy (167 of 300 measured), so `family()` walks a deterministic
   salt until an instance passes rather than touching the pinned dev fixture. Refused if the arm
   changed after its freeze, or if the family directory exists (a family is generated once, never
   regenerated to fit the numbers).
3. `measure --base B --cand X` — runs each rep as a separate single-rep run, alternating arm order
   every rep, and merges the reps with real IDs 1..k.
4. `decide --dir D --dev-base R --dev-cand R` — the development pair must pass `gate.py` first
   (the floor); then the confirmation pair must pass provenance (seed, generated judge hash, run
   stamp after freeze, frozen arm bytes) and the one-sided exact sign test at
   `policy.json confirmation.alpha` (0.2: at least 3 of 7 tasks won, no loss). Per-task outcomes,
   Wilson intervals and the p-value are printed. An equal-pass token win is `CONFIRM_COST`, never a
   capability gain.

Held-out answers are commit-then-reveal (agenda #308, 2026-11-23): the public family carries inputs
and a per-task `answer_commit`, never `verify_files`; the sealed store is 0600 in a 0700 directory
and `run.py --answers` reveals it only after the arm has run, refusing any entry that does not hash
to the commitment (the commitment covers the generated known-good answer too). `decide` re-checks
the file hash and every commitment before reading a score. `contract.py` freezes the judge half —
fixtures, judge code, policy and the execution manifest — independently of the candidate and voids a
confirmation if any of it drifted.

Honest limit, stated rather than hidden: the generator code is public, so this is *seeded
post-freeze variants*, not a judge the proposer could never inspect. The seal is non-reference +
file mode + commitment, and since task #413 the arm also runs inside `bin/pi-sandbox`: only the task
workdir and the pi install are mounted, so the sealed store is a missing path rather than a
permission (proved by `run.py --selftest-sandbox`, pinned in `tests/pi-selfimprove-sandbox.sh`).
What the seed guarantees is that the
instantiated cases did not exist when the candidate was written. The ten-task family
costs about 60 single-rep task runs per confirmation; the pinned 18-case test costs nothing.
`selftest_confirm.py` holds the family shape itself (task #770): the three `injection-audit` variants
must be present, distinct, and never the pinned dev instance (seed 1709), and twenty seeds whose
first injection candidate fails the truth-table assert must still produce a family, so the salt
walk cannot regress into a refusal.

## At ceiling: the cost axis (cycle 15)

Three cycles (10, 11, 12, 15) failed to find a task class where the base arm drops below 1.0; input
size, dependency depth and prose volume all collapse into "the model scripts it". A saturated suite
makes the gate unable to accept anything, so `policy.json` now carries `gate.cost_win_frac` (0.10):
an arm at k≥3 with no regression that cuts **output** tokens by ≥10% is accepted as
`ACCEPT_COST`. Since 2026-12-19 (agenda #1057) that reads any delta below `min_delta`, not only an
exact tie: cand-cost-v4 was zero-regression at delta +1 and −27% output tokens, and HOLDed in the
gap between the two rules. It is still labelled as cost, never as capability, and is re-measured
next cycle. Capability headroom must come from somewhere else — bigger inputs are not it.

## Cycle 16: authored output under many constraints (falsified, 2026-11-19)

The class was added (`release-brief`, `upgrade-brief`, suite v5): author a release brief under ~20
simultaneous stated rules — word band, banned words, section counts, id/ticket/kind
cross-references, per-kind summary numbers, self-hash. With a *fair* judge the base arm passes
6/6 at k=3; the two earlier "failures" (0/6, then 4/6) were judge defects — a quoted YAML scalar
and a trailing period the POLICY prose never showed. Replaying the saved artifacts against the
fixed judge is what proved it, and `selftest.py` now pins a third answer per fixture (`tolerant`,
an equivalent representation) that must pass, so over-strictness is caught before a run is blamed
on the arm.

Consequence: a fully specified deterministic task does not discriminate for this base model,
however many constraints it carries. Headroom has to come from a different axis — judged quality
with its own calibration, an interactive/adversarial oracle, or cost (which the gate already
accepts as ACCEPT_COST) — and a failure manufactured by tightening unstated prose is a judge
defect, not headroom.

## Cycles 17–18: bulk rules, then counterfactual attribution (both falsified, 2026-11-21/24)

Cycle 17 (`audit-mix`, suite v6): 4.8k sparse log lines, twelve shards, seven simultaneously stated
reduction rules, truth generated from the rows — base 6/6 at k=3 after a fair judge. Cycle 18
(`impact-audit`, suite v7): the same inputs, but the answer must also report, for each of four named
rules (`alias`, `tentative`, `exclude`, `units`), the `n`/`ms` recomputed with that one rule disabled
— base 4/4 (k=1 probe + k=3), $0.078. The arm writes one parameterised fold and re-runs it with a
flag, so four counterfactual folds cost it a loop, not a reasoning step.

The falsified list is now exhaustive for this shape of task: input size, dependency depth, prose
volume, constraint count, judged quality (calibration below the effect size and blind to
compliance), and attribution. Stated conclusion, not implied: **a deterministic, fully specified
judge cannot produce capability headroom for this arm**. The remaining axis is held-out/stochastic —
an input that changes under the arm, or a multi-turn scripted oracle, so correctness requires
re-checking after acting instead of one fold (agenda #456; #308 and #267 are closed). New
deterministic classes may still be added as *floors* (both audit classes are), but they must be
proposed as floors, not as headroom.

## Cycle 19: the interactive/adversarial oracle (falsified, 2026-11-24)

`oracle-fold` (suite v8) built the mechanism the previous conclusion named: `run.py` can now run a
judge-owned probe after the arm's first turn, feed the failing case back for one revision, and
require the deterministic verifier's full case set (6 of 9 cases held back from the probe) to pass.
The probe program lives outside the workdir, so it is not readable between turns; usage is summed
over turns. The base arm passed the probe on its first call in 4/4 runs (k=1 + k=3, $0.0085/3), so
the class saturates as authored — the seventh such falsification. The mechanism is kept as a floor
and as the substrate for the remaining sub-axis (a concurrent writer changing the input during the
run, #456a). Cost measured: one call when correct, two when a probe fails.

## Review (the part that keeps it relevant)

`bin/pi-review` walks the setup, not the metrics: AGENTS.md size/dangling refs, suite saturation and
evidence age, unverified delegation share and dead roster entries, brief budget ratio, guard/timer
health, skill frontmatter, publish attempt age, stale PDSA cycles. It writes `review.md`, exits 1 on
a hard failure, runs weekly (`pi-review.timer`) and `pi-preflight` fails when the review is >10 days
old. Metrics catch a system that degrades; the review catches one that stopped mattering.

## Snapshot boundaries (what a reader can and cannot reproduce)

Published: `agent/selfimprove/` (suite, fixtures, runner, gate, proposal + audit, maintain, the
design and decision log) and the allowlisted harness around it. The snapshot is a working personal
harness, not an installer.

- **Environment tested:** Arch Linux, Python ≥ 3.11 (the gate and tests are stdlib-only), Pi ≥ 1.5.
  The external review ran `selftest_gate.py` and `maintain.py --check` on Python 3.13/Windows and
  both passed; model runs were not exercised there.
- **Minimal checks that need no model:**
  `python3 agent/selfimprove/selftest_gate.py` (35 gate cases),
  `python3 agent/selfimprove/selftest_run.py` (5 runner cases) and
  `python3 agent/selfimprove/maintain.py --check` (suite hash, ledger chain, archive completeness).
- **Needs a model:** `run.py --arm arms/base.md --tasks <id> --reps 3` (spends tokens; `--model
  local/<gguf>` makes it $0 when a local router is configured).
- **Deliberately unpublished:** session logs, memory DB/journal, delegation ledger, research caches,
  `auth.json`, the local-model router and Laya weights. The runner loads only what the suite names,
  so their absence affects the arms, not the gate's arithmetic.
- **A pair to inspect the gate with:** fabricate two result files (the helper in `selftest_gate.py`
  shows every required field) and run `gate.py base.json cand.json --diagnose --skip-audit`; a
  genuine gain must print `DIAGNOSTIC ACCEPT` and exit 4, never a promotion, and an unequal-rep
  pair must print `VOID`.

At a saturated suite the order is deliberate: an equal-pass pair with a reproducible output-token
win prints `ACCEPT_COST` (efficiency only, never capability); the `UNINFORMATIVE` hold applies only
when there is no cost win. Before 2026-11-20 the ceiling check ran first and made `ACCEPT_COST`
unreachable there, contradicting this file and `policy.json` v2.

## Maintenance (the part that keeps it alive)

- `maintain.py --check` after every session that mutates the genome; exits non-zero if the suite
  hash drifted, the ledger chain is broken, or an accepted arm is missing from `arms/archive/`.
- Weekly: `mem consolidate --digest`, and re-read this design's PDSA cycle. Scheduled by a
  systemd --user timer (`selfimprove-maintain.timer`), no LLM calls, so it costs nothing.
- Any accepted arm must land in `AGENTS.md`/`skills/` only via a human-visible diff in git. The
  agent dir is a git repo (that is the harness history this snapshot is cut from); `harness_rev`
  records its HEAD per run, so a ledger row can always be traced to the tree that produced it.

## The Rust pure gate (roadmap Phase 1, 2026-12-06)

`rust/pi-gate/` is a typed decision core behind the Python gate, not a replacement for it:

- `src/lib.rs` holds `decide(base: &Run, cand: &Run, arm_facts, audit_refused, &Opts) -> Verdict`.
  It has no filesystem, clock, environment or subprocess access: the same two records always print
  the same verdict in the same words. `Run`, `Row` and `PassVal` are `serde` types; a `pass: 5`, a
  string, or a missing repetition ID is represented as data and refused, never coerced.
- `src/main.rs` is the only I/O: it reads the two result records, measures each arm file's sha256,
  reads the policy floors and prints the verdict. It does **not** run the tamper audit.
- `audit.py` and the argument/policy floors stay in `gate.py`. `gate.py --engine rust` runs the
  audit first (Python), passes the outcome (`--audit ok|failed|skipped`), and returns the Rust exit
  code. Default stays `--engine python`; the audit is never optional on either path.
- `rust/diff.py` is the equivalence instrument: every recorded pair under `runs/` (61) plus 20
  synthetic fixtures covering each refusal and each 0/2/3/4 branch. Contract compared is the exit
  code and the verdict token, and the Rust output is run twice to prove determinism.
  `tests/pi-gate-rust.sh` builds offline, runs the 4 unit tests, and requires `82/82 agree`.
- Measured 2026-12-06: `82/82 agree`, `61` recorded pairs, exit codes `0/2/3/4` covered;
  Rust determinism byte-identical across two runs; the suite runs in ~21 s from clean target.
- Release-path rule: Rust may be used only while the differential is green on the *current*
  fixtures, and a policy/threshold change that adds a branch must add a fixture before
  `--engine rust` is trusted again. The audit refusal is documented as strictly stricter on the
  Python side (it prints `audit.py`'s own output), so an audit refusal is taken before Rust runs.
