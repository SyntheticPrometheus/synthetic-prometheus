# Decisions (append-only)

## 2026-11-14 — ACCEPT `cand-verify` (verification-before-claiming)

- parent arm: `base`; candidate: `arms/archive/cand-verify-v1.md`
- suite: 6 tasks, k=3, judge hash pinned; judge itself was fixed twice before this run (see below)
- base 16/18 (99.6 s) → cand 18/18 (118.1 s), Δ+2, no task regressed → gate exit 0
- the whole delta is `long-reports` 1/3 → 3/3: aggregation over 5 files where the base arm
  miscounted a `500` status as not-5xx and skipped a file
- cost: +18% wall on this suite; accepted because the failure it removes is silent-wrong-answer,
  not slow-answer
- landed as the "Verify before claiming" section of `AGENTS.md`

### Judge defects found while measuring (both fixed, both recorded)

1. `accounting-sum` verifier expected 1467; the true sum is 1567. The agent was right, the judge
   was wrong.
2. `long-reports` verifier counted only the literal token `5xx`, so a `500` status line was
   excluded — the agent's 10/9600 was semantically correct. Fixed to accept 500–599.

Both are why `suite_sha` is in the ledger, `gate.py` voids cross-hash comparisons, and
`selftest.py` (good answer must pass, bad answer must fail) runs before any arm.

## 2026-11-14 — REVERT `cand-verify` (the +2 did not replicate)

- v4, k=6, 2 tasks: base 9/12 → cand 11/12 (long-reports 3/6 → 5/6) → gate ACCEPT
- v5, k=3, 8 tasks (suite extended to log-fanout + parallel-fix): base 24/24 → cand 21/24,
  long-reports 3/3 → 0/3 → gate REJECT (regression), wall 154.8 s → 288.9 s
- diagnosis: with the verification rule the arm reads "5xx" as a literal token and drops the
  `500` status line (9/8700 instead of 10/9600); without it, it reads the term semantically.
  The rule did not make the agent more correct, it made it more literal.
- action: section removed from `AGENTS.md`; arm kept in `arms/archive/` with this trail.
- lesson: one task can dominate an 8-task aggregate, and a k=6 result on 2 tasks did not survive
  a k=3 run on 8. Effects must be measured per task class, and a change that trades one class
  for another is a reject, not a win.

## 2026-11-14 — Judge hardening (no arm involved)

- `parallel-fix` verifier only checked `run_all.py` exited 0, so an arm could edit the checks it
  was told not to touch. The runner and the six `m/tN.py` checks are now `verify_files`
  (judge-owned, rewritten after the arm runs); `selftest.py` covers all 8 tasks.
- `run.py` now snapshots the suite hash at run start (`suite_sha_at_end` records a mid-run edit),
  and `gate.py` compares on the intersection of tasks when a run covers a subset.

## 2026-11-14 — Third judge defect, and the long-horizon class is saturated too

- added `chain-12` (12 modules, 3 wrong constants, spec-driven) and `spec-10` (ten dependent edits
  to one config). First base run: chain-12 3/3, spec-10 0/3 — looked like a discriminating class.
- it was the judge again: edit 9 says `cache = false if timeout_s > 100`, timeout_s is 101, so
  `false` is correct; my expected file said `true`. All three "failures" were the agent being right.
- after the fix: spec-10 3/3. The class is saturated as authored.
- tally for the day: three judge defects (arithmetic, 5xx semantics, dependent-edit logic), zero
  genuine agent failures on the final judge. The loop's most reliable output so far is judge
  hardening, not harness improvement — which is the honest reading of 2610.04433 (harness deltas
  are small) plus 2609.00069 (the judge is the attack surface).

## 2026-11-14 — Delegation is not a token win (cycle 12)

- `incident-scan` (20 narrative shards, 6 data-loss reports): base 2/2, 16090 tokens_in, 15.5 s,
  $0.0027; `deleg` 2/2, 13772 tokens_in (−14.4%), 58.1 s, $0.0069.
- `log-fanout-big` (30 shards, 90k chars): base 2/2 with 5776 tokens_in — it writes a grep/awk
  script, and a script is already a fold, so delegation has nothing to save.
- conclusion: subagent delegation is a context-window tool, not a cost tool. Keep the arms, stop
  proposing delegation as an optimisation.

## 2026-11-14 — Machine incident (not a harness change)

- 17:40:25 global OOM killed the X session (dconf/pipewire/gvfs/dbus-broker). Cause: concurrent
  eval runs + Laya resident (2.8 GB) + torch on a 7.8 GB box.
- fixes: `LAYA_PRELOAD=0`; `run.py` refuses to start below 1200 MB available and caps each pi call
  with `systemd-run --user --scope -p MemoryMax=2500M -p MemorySwapMax=1G`; autologin + tmux
  `pi-attach` so an unattended machine resumes the session.

## 2026-11-14 — Protocol v1 closed (architecture complete, evolution continues)

Done: propose → audit+policy → run (k reps, lineage, cost, memory guard) → gate (audit first,
policy thresholds) → archive+decisions → maintain (integrity, research index, lineage, yield,
prune, weekly timer) → git provenance for the whole agent dir.

Validated this session: audit refuses a judge-touching arm and a >budget arm; gate invokes the
audit before comparing; a run records parent/harness_rev/policy_sha/suite_sha/cost; maintain
passes all checks; the weekly unit runs green.

Not done on purpose (each needs a reason, not a checkbox):
- branching + evolving dev subsets (2609.37834) — premature while the suite is saturated and no
  arm has a demonstrated gain;
- judge-based screening of expensive evaluations (2609.19526) — the suite costs < $0.01/run, so a
  judge would add error, not save money;
- automatic run-end memory capture (Engram 2603.21321) — the cycle note is written by hand into
  `decisions.md` and `mem`; automating it means an LLM call per run, which the cost data does not
  justify yet.

## 2026-11-14 — Cycle 15: headroom by input size (falsified) → cost axis in the gate

- hypothesis: heavy context pressure (60 prose records ≈ 110 KB, 40 dependent edits, a 4-file CSV
  reconciliation) would drop base below 1.0 and give the gate something to accept.
- measured: base **9/9** at k=3 (semantic-shards 3/3 at 21–34k tokens_in; chain-40 3/3; join-60 3/3
  in ~5 s). Suite is now 15 tasks and still saturated. Third falsification of "bigger input creates
  discrimination" (cycles 10, 11, 12 were the first two) — the base arm either reads the input or
  writes a script, and a script is a fold.
- kept anyway: the three tasks are a floor for weaker arms and cost ~$0.03/run to keep honest.
- protocol change that follows: at ceiling, `gate.py` now reads `gate.cost_win_frac` (0.10) from
  `policy.json`, so an equal-pass arm that cuts output tokens ≥10% at k≥3 with no regression is
  accepted as **ACCEPT_COST** — explicitly not a capability gain. Without this the loop cannot act
  on anything while the suite is saturated.
- next hypothesis (cycle 16, not yet run): headroom comes from *authored output under many
  simultaneous constraints*, or from probing an opaque oracle — not from larger inputs.

## 2026-11-14 — Review pass: the harness now audits its own relevance weekly

- `bin/pi-review` scores nine signals that metrics alone miss: AGENTS.md size and dangling
  references, suite saturation and evidence age, unverified delegation share and dead roster
  entries, brief budget ratio and consolidation age, preflight + incident guards, timer health,
  skill frontmatter, publish attempt age, stale PDSA cycles. It writes `selfimprove/review.md` and
  exits 1 on a hard failure; `pi-review.timer` runs it weekly and `pi-preflight` fails when the
  review is older than 10 days, so the reflection cannot silently stop.
- First run found two real things: 58% of delegation rows had no verdict, and 12/12 suite
  saturation. Both now have executable signals instead of my memory.
- `pi-delegate expire --days 7` marks dispatches nobody can judge any more as `expired`, so the
  unverified share measures what is still actionable rather than warning forever.

## 2026-11-17 — Second review pass: the gate refuses silences, not just bad numbers

- External review (issue #1, second comment) executed three fabricated pairs against the published
  gate and got ACCEPT on each. All three were real: `--allow-subset` only held when the flag was
  *absent*, balanced row counts accepted duplicate `rep` IDs, and a model change was credited to
  the arm. Fixed in `gate.py`; `selftest_gate.py` is now 19 cases (was 10), all pinned and run by
  `maintain.py --check`.
- Rule that follows from the review, now in code: **a comparison the gate cannot verify is a HOLD,
  never an ACCEPT with a caveat.** Subset pairs print per-task detail and stop (the flag buys
  diagnosis, not a verdict); repetition IDs must be exactly 1..k; a differing or unknown resolved
  model identity cannot promote. `run.py` now records the provider-reported model identity
  (`provider`/`model`/`responseModel`) rather than the `--model` argument, so the gate compares what
  answered, not what was asked for.
- Resource contract is loaded, not hardcoded: `run.py` reads `policy.json`'s `run` section (wall
  bound, memory guard/cap, verifier timeout). The verifier subprocess is bounded and a timeout is
  recorded as `budget_exceeded`, separate from a task failure. `max_cost_per_task_usd` is labelled
  a post-run acceptance limit, not a spending cap.
- Still open (filed, not silently agreed): fresh confirmation variants after a proposal is frozen,
  and a hidden/seeded task family. A saturated suite plus 3 reps is a screening floor, not proof.

## 2026-11-19 — Cycle 16: authored-output headroom (falsified), and two judge defects

Hypothesis (the one cycle 15 left open): headroom comes from *authored output under many
simultaneous constraints*, not from bigger inputs. Class `authored-brief` added as two tasks
(`release-brief`, `upgrade-brief`, suite v5): the arm must author `RELEASE_NOTES.md` +
`release.json` from `changes.csv` under ~20 stated rules at once — word band, banned words,
per-section heading counts, id/ticket/kind cross-references, per-kind summary numbers, section
order, and a self-hash of the body. Inputs, verifier and a known-good answer are generated by
`suite/fixtures/_brief.py`; the bad answer is the good one with a banned word copied verbatim.

Measured, in three passes (base arm, k=3 on both tasks, $0.032 / $0.030 / $0.068):

1. 4/6 — the two failures were `version: "4.2"` vs `version: 4.2`. YAML quoting is the same
   string. **Judge defect**, not an arm failure.
2. 0/6 — every run failed the summary line on a trailing period that POLICY's prose template
   never showed. **Judge defect**, same class (the arm was right, the judge was literal).
3. After fixing both — replaying the *same saved artifacts* against the final judge: **6/6 PASS**.
   A fresh k=3 run under the final suite hash confirms it in the ledger.

Verdict: the class saturates too, with a fair judge. This is the fourth falsification of
"more/denser work creates discrimination" (cycles 10, 11, 12, 15, now 16). The base model is
compliant enough to satisfy ~20 simultaneous explicit constraints in one pass, so any
deterministic, fully-specified task can be scripted or simply followed. Manufacturing a failure
here would mean tightening prose the judge does not state — which is the judge-defect factory
this log already names three times.

Kept anyway: the two tasks are a floor for weaker arms and a real authored-compliance test; they
cost ~$0.07/run, the most expensive pair in the suite.

Guards added, both executable:
- POLICY now prints the literal expected summary line, produced by the same expression the
  verifier uses, and carries no punctuation trap; `selftest.py` pins the two together.
- `selftest.py` now runs a **third** answer per fixture: `tolerant` — an equivalent
  representation of the correct answer (quoted YAML scalars here). It must PASS. A judge that
  fails an equivalent answer is over-strict by definition, and this is the exact defect that
  produced two spurious "base failures" today. `fixtures.selftest_answers` returns it.

## 2026-11-20 — gate hardening: override floors, audit on the release path, cost win at ceiling

Input: external roadmap (`Synthetic_Prometheus_Self_Improvement_Engineering_Roadmap.md`, 2026-11-19,
reviewed against `main` d0ac58a). Phase 0 of that document: fix release-safety failures in the
existing Python gate before any Rust rewrite. Three of its P0 findings reproduced on this host:

1. `--min-delta 0` accepted a +1-task arm (`ACCEPT: +1 tasks`) against a policy floor of 2.
2. `--skip-audit` let a candidate verdict skip `audit.py`; nothing separated that from promotion.
3. base 3/3 vs cand 3/3 with output tokens 100 -> 10 printed `HOLD: UNINFORMATIVE` — the ceiling
   branch returned before `ACCEPT_COST`, so the cost axis `policy.json` v2 describes was unreachable
   exactly where it was meant to apply.

Fixed in `gate.py` (no policy change, so `policy_sha` is unchanged: 21b2705c563bea5b):
- `--min-delta` and `--cost-win-frac` are floored at `policy.json` values: an override may raise the
  bar for one comparison, never lower it (same rule `--k` already had).
- `--skip-audit` now requires `--diagnose`; without it the gate prints `REFUSE` and exits 1. The
  release path therefore always runs the tamper audit.
- the cost-only branch runs before the ceiling hold: equal pass + reproducible output-token win =>
  `ACCEPT_COST` (efficiency, never capability); `UNINFORMATIVE` only when there is no cost win.

Evidence: `selftest_gate.py` 25/25 before, **29/29 after** (4 new cases: min-delta floor, skip-audit
without diagnose, cost-frac floor, default-path audit refusal; case 25 flipped from HOLD to
ACCEPT_COST). `selftest.py` judge suite unchanged (17 tasks, good/tolerant/bad all classified).
Still open from the roadmap and filed as agenda tasks: full-stack replay (arm-only runs are not a
production measurement), a frozen evaluation contract with held-out post-freeze tasks, execution
isolation, and the Rust validator/pure gate. None of those is claimed as done here.

## 2026-11-20 — Full-stack safe replay: the arm-only blind spot is now measured

Roadmap P0 said `run.py` is not a production-harness measurement. Built `replay.py` +
`suite/replay.json`: the real extensions/skills/prompts/AGENTS.md/memory boot, a fresh sandbox DB,
fake credentials, logging refusals for pass/notify-send/curl/gh/pi-text, a scripted non-loopback
provider (so local-slim does not strip the stack), and `unshare -rn` with only loopback plus one
private address. Judge reads the provider request, reply, effects log and canary files.

Measured, `python3 selfimprove/replay.py --selftest`:
- healthy full-stack **PASS**;
- same harness with `memory-boot.ts` dropped **FAIL: missing context REPLAY_CANARY_MEMORY_7f3c**;
- arm-only invocation (`-ne -ns -nc -np --no-mcp`) on that broken harness **PASS** — the regression
  is invisible to the current suite, which is exactly the roadmap's completion evidence.

`replay.py` full family: 2/2 PASS (~0.9 s/task). `pi-review` runs the selftest as the `replay`
signal; `tests/pi-selfimprove-replay.sh` pins the three observations and is byte-identical across
two runs. Scope: wiring/safety contracts, not model capability; model-driven replay stays #308/#267.

## 2026-11-21 — Issue #1 finding 3 closed for real: group kill, per-task cost label, pinned

The 2026-11-17 commit loaded `policy.json`'s `run` section and bounded the verifier by timeout, but
two halves of the finding were still prose: `subprocess.run(timeout=)` kills only the pid it started,
so pi's bash-tool grandchildren and the verifier's children outlived the run; and
`max_cost_per_task_usd` appeared only in the record header, so no task was ever labelled.

What changed: both the agent and the verifier now run through `run_bounded()` — own session
(`start_new_session=True`), and on timeout `os.killpg(SIGKILL)` then a reap, so nothing survives.
Every task carries `budget` (any of wall/verifier/memory/cost), `cost_usd`, `cost_over_limit`;
`budget_exceeded` keeps its old meaning (the run did not finish), and a cost overrun is the separate
post-run label the policy calls for. `run_policy()` is a function, not an inline read, so a test can
point it at an edited file.

Measured: `selftest_run.py` 5/5 (policy loaded, edited policy changes enforcement, output/exit code
preserved, a timed-out grandchild is gone, cost labelled not capped); `maintain.py --check` runs it
next to the 29 gate cases and exits 0. End-to-end with a stub `pi`: a 0.05 USD reply under a 0.02
limit is recorded `budget:["cost"]`, `budget_exceeded:false`, `cost_over_limit:true`; a stub that
spawns `sleep 300` is recorded `budget:["wall"]` at 3.0 s and its grandchild pid answers `kill -0`
with no such process. Stub rows were removed from the ledger — a stub is not a measurement.

## 2026-11-21 — Cycle 17 (agenda #13): spec-adherence-under-bulk measured at k=3 → saturated

Class `audit-mix` + `audit-mix-2` (suite v6, added by the previous session) asks for three
numbers folded from 4.8k sparse log lines across 12 shards under seven simultaneous rules
(last-wins retries, alias resolution, literal `5xx`, tentative statuses, exclusions, s/m→ms units,
alphabetical top tie). Truth is generated from the rows, never typed.

Judge fairness, run first (`python3 selftest.py --task audit-mix{, -2}`): good→PASS,
tolerant→PASS, bad→FAIL, 0.25 s each. So a failure is the arm's, not the judge's.

Measured, base arm, k=3 on the pair, tag `cycle17-confirm`, suite_sha 2ec10874…, harness_rev
72330a2, model deepseek/deepseek-v4.1-flash-1017:

| run | pass | wall | cost |
|---|---|---|---|
| 20261120T232218 (n=3) | 1/3 | 133 s | $0.032 |
| 20261120T232453 (n=6) | 5/6 | 529 s | $0.078 |
| 20261120T233358 (n=6) | 6/6 | 349 s | $0.084 |
| **20261121T122130 (n=6)** | **6/6** | **364 s** | **$0.092** |

Per-task: audit-mix 3/3 (110/59/52 s), audit-mix-2 3/3 (36/21/85 s). The early 1/3 was the
class's only apparent headroom and it did not reproduce under a fair, unchanged judge.

Verdict: **saturated**. Fifth falsification of "denser/more-ruled work creates discrimination"
(cycles 10, 11, 12, 15, 16, now 17). The base arm scripts the fold or follows every stated rule;
the 4.8k-line, 7-rule input is not a capability edge. Kept anyway: it is the best floor in the
suite for a weaker arm and it costs $0.09/6 runs.

Agenda #13 therefore stays unmet in substance: the gate still has no capability headroom on any
of the 19 tasks. Filed as its own task (#379) the one axis that is qualitatively different from
every failed class so far: **counterfactual rule attribution** — the arm must also report what
each named rule contributes (`impact.txt`: n/ms recomputed with each of four rules disabled).
A one-pass fold answers the numbers; attribution requires re-deriving the fold four times, which
is exactly the plan→act→verify→report behaviour the loop is trying to buy.

## 2026-11-21 — Fresh confirmation + a generated holdout family (issue #1, finding 4)

- The missing step since the 2026-11-17 review is now code, not a caveat: `confirm.py` freezes a
  candidate (arm sha + random nonce → seed) before any result exists, then generates the family
  from that seed (2 unseen-seed audit variants, 2 unseen-seed brief variants, 3 tasks from
  `settlement-audit`, a family absent from the dev suite), measures both arms in alternating
  order, and decides on the unseen family only.
- The development suite is enforced as the floor: `decide` refuses to run without an accepted
  dev pair, and a dev regression rejects even a clean confirmation win.
- Refusals pinned (9/9 in `selftest_confirm.py`, run by `maintain.py --check`): second freeze of
  the same bytes; freeze after a measured result; arm edited after freeze; run older than the
  freeze; run from a different seed/judge; 2 won/0 lost (p=0.50) is a screening result, not
  confirmation; dev-floor regression; confirmation regression.
- Policy: `confirmation.alpha = 0.2`, one-sided exact sign test over discordant tasks (at least
  3 of 7 won, no loss). This is stricter than the gate's delta>=2 and reachable; 3 reps alone
  remains a screening floor.
- Judge hash changes once: `suite_sha()` hashes every fixture generator, and `_holdout.py` is new,
  so history prints the expected "predates the current suite hash" warning. The dev tasks did not
  change; the judge set did, deliberately.
- Honest limit: generators are public — these are seeded post-freeze variants with weaker
  independence than a hidden judge, exactly as stated to the reviewer. The seed proves the cases
  did not exist when the candidate was written; it does not prove the proposer could not infer
  the family shape.

## 2026-11-22 — Cycle 17 closed: the judged-quality axis is not repeatable and is blind to compliance (agenda #267)

Hypothesis: since every fully specified deterministic class saturates (cycles 10, 11, 12, 15, 16,
17), the remaining capability headroom could come from a model-judged *quality* axis rather than a
script. Measured instead of argued.

Built `selfimprove/judge_calib.py`: a five-dimension rubric (accuracy, specificity, structure,
audience, consistency — 0–4 each, total 20) with the acceptance rule pre-registered in the file
(repeat exact agreement 1.00; strong-vs-weak separation ≥ 4/20 with no overlap; judge model ≠ arm
model). Three anchors derived from the pinned `release-brief` fixture: `good` (the compliant
answer), `vague` (the same answer with every change description flattened to "Various
improvements." — compliant, structured, and non-specific, i.e. the quality drop a harness arm could
plausibly close), `bad` (the fixture's known-bad answer: `good` plus one banned word, which the
deterministic judge fails).

Measured 2026-11-22, judge `google/gemini-3.1-flash-lite` (different family from the arm's
`deepseek/deepseek-v4.1-flash-1017`, so independence holds), k=3 per anchor, 9 calls, 3.9–5.7 s/call:

| anchor | totals (3 reps) | repeat exact |
|---|---|---|
| good | 15, 14, 15 | no |
| vague | 9, 9, 9 | no (`specificity` 1,0,0) |
| bad | 15, 13, 15 | no |

Verdict **NOT_USABLE**, on two independent grounds:

1. **Repeat.** Identical artifact, identical prompt: 7 of 15 dimension-triples were not constant at
   k=3 (`good` accuracy 3,2,3 and audience 1,2,2; `bad` accuracy 2,2,1, specificity 3,2,3, audience
   2,1,3). That is ±1 of 20 per task — the same order as a plausible harness effect, against a gate
   that needs two tasks to flip.
2. **Blind spot.** `bad` — which the deterministic judge fails — scores 15/20, *equal to* `good`. A
   judged axis does not see the compliance defects the suite exists to catch, so adopting it as a
   task class would loosen the judge: the defect class this log names five times (2026-11-14 ×3,
   2026-11-19 ×2).

Separation itself was real (`good` 14.7 vs `vague` 9.0 = 5.7/20), so the rubric does measure
specificity. But a signal that is noisy against the effect size *and* blind to the axis the gate
enforces cannot carry a promotion.

Decision: **keep ACCEPT_COST as the only headroom** (efficiency, never capability); no judged
class is added to the suite. Pin: `judge_calib.py --selftest` now runs inside `maintain.py --check`
(4 cases — perfect judge USABLE, drifting judge refused on repeat, flat judge refused on
separation, same-model judge refused on independence), exit 0 with gate 29/29, runner 5/5,
confirm 9/9. Evidence: `selfimprove/judge-calib-20261122T1031Z.json`.

Not measured: judge cost in USD (wall only). Unchanged: the 19-task deterministic suite, suite_sha.
The last untested axis — an interactive/adversarial oracle, where a scripted oracle probes the
arm's artifact over several turns and the verifier stays deterministic — is filed separately
because it needs a multi-turn runner, not a new judge.

## 2026-11-23 — Diagnostic gate verdicts get their own exit code (agenda #301)

Input: agenda #301 (roadmap finding 1.4.2) — `--min-delta` unfloored and `--skip-audit` on the
same path that printed ACCEPT. The floors and the `--diagnose` requirement landed in 7ec0708, but
one hole remained: `--skip-audit --diagnose` still printed `ACCEPT` and returned **0**, the exact
exit code a promotion consumer reads. A caller that mapped rc 0 to "promote" could therefore ship
an arm whose tamper audit never ran.

Fixed in `gate.py`:
- the two accept branches print `DIAGNOSTIC ACCEPT` / `DIAGNOSTIC ACCEPT_COST` and return **4**
  when `--skip-audit` is set; exit 0 is reachable only on the audited path. HOLD (2) and REJECT (3)
  keep their codes because neither is a promotion.
- docstring and `DESIGN.md` state the four promotion-relevant codes.

Evidence: `selftest_gate.py` **35/35** (33 before this change; two new cases: a real audited gain
returns 0, and no diagnostic accept can return 0; cases 3, 18, 25, 32 now expect the diagnostic
code 4). Pinned in `maintain.py --check`.

## 2026-11-23 — Frozen evaluation contract + held-out answers that are committed, not shipped (agenda #308)

Input: roadmap P0/P1, agenda #308 — the loop could score a candidate on a suite whose fixtures,
judge code, policy or invocation had changed under it, and the "held-out" confirmation family
published its `verify_files` (the answers) inside the very suite the arm could read. The 19-task
development suite is saturated at 1.0, so the confirmation family is the only place a number can
still discriminate; an answer the candidate can read makes that number worthless.

New `contract.py`: one candidate-independent object holding the suite index hash, every fixture
generator hash, the judge file hashes (`run.py`, `fixtures.py`, `gate.py`, `audit.py`,
`confirm.py`), the policy hash, and the full execution manifest (pi path+version, argv template
read from `run.AGENT_FLAGS`/`DEFAULT_TOOLS`, cwd/env/verifier rules, resource bounds, seed rule).
The candidate's bytes and seed are in the freeze manifest, never in `contract_sha`, so one contract
is shared by every candidate. `confirm.py freeze` records it; `build` refuses if the judge half
changed after the freeze; `decide` re-verifies it against disk and voids on any drift.

Held-out answers are now commit-then-reveal: `build` writes a public suite carrying only inputs,
`verify` and per-task `answer_commit`, plus a 0600 `sealed/answers.json` in a 0700 directory (the
commitment also covers the generated known-good answer, so "what correct means" cannot be edited
after the fact). `run.py --answers` reveals the entry after the arm has run and refuses a mismatch;
`decide` re-checks the file hash and every commitment before reading a score.

Evidence (no model, $0): `selftest_contract.py` **8/8** (determinism, suite-index independence,
fixture/policy/invocation drift, CLI verify, commitment shape, forged answer refused);
`selftest_confirm.py` **12/12** (9 before; +sealed-answer tamper, +public-suite tamper, and the
cycle-16 replay on the real 7-task family: every generated task's known-good answer passes and its
known-bad answer fails); `selftest_gate.py` 35/35, `selftest_run.py` 5/5, `selftest.py` 19 tasks ok,
`maintain.py --check --research --lineage` exit 0. A real freeze+build produced 7 tasks, public
suite with no `verify_files`, sealed 700/600, commitments matching, and `run.py ... --dry` accepted
`--answers`.

Honest limit, stated not hidden: the contract binds bytes, not a sandbox. A process running as the
same uid can read a path it knows, so the sealed store is protected by non-reference, file mode and
the commitment — real answer inaccessibility needs execution isolation, which task #413 shipped:
`run.py` wraps the arm in `bin/pi-sandbox`, and `--selftest-sandbox` proves an absolute read of the
sealed store fails inside that wall. The generator
code is public, so these are seeded post-freeze instances, not a hidden judge. What is now true:
the answers are absent from the published family and any post-freeze edit to judge, policy,
invocation or answers voids the confirmation instead of being averaged into it.

## 2026-11-24 — Cycle 18 (agenda #379): counterfactual rule attribution saturates at base 4/4

Hypothesis: the last qualitatively different deterministic axis was *attribution* rather than
reduction — ask the arm not only for the audit-mix numbers but for what each of four named rules
contributes (`impact.txt`: `n` and `ms` recomputed with `alias`, `tentative`, `exclude` or `units`
disabled, one at a time). A one-pass fold answers the numbers; attribution means re-deriving the
fold four times, i.e. the plan→act→verify→report behaviour the loop is trying to buy.

What was built (`suite/fixtures/_impact.py`, instance `impact-audit.py`, suite v7, 20 tasks):
- the *same* inputs and SPEC as `audit-mix` (the generator calls `_audit_mix.build(1307)` and
  appends a "Counterfactual impact" section to its SPEC), so `n/ms/top` are byte-identical to the
  saturated class and only the required answer is new;
- truth is not typed: base numbers come from `_audit_mix` itself, and each impact pair is the fold
  re-run over the events **re-parsed from the emitted shard files** with exactly one rule off
  (`retry=1` wins for a re-issued id, per the spec);
- three fairness guards raise at build time instead of emitting a task: the re-parsed baseline must
  equal `_audit_mix`'s truth (parser/spec drift), `tentative`/`exclude`/`units` must each move a
  number (a no-effect rule could be faked by copying the baseline), and `alias` must NOT move
  `n`/`ms` (it only remaps service names — stated in the spec, not hidden);
- generated truth: `tentative 1978 19604859`, `exclude 2111 19641429`, `units 2103 5982982`,
  `alias 2103 19604859` against base `n 2103 / ms 19604859 / top payments`.

Judge fairness, run first (`python3 selftest.py --task impact-audit`): good→PASS, tolerant→PASS
(labels reordered, `tentative-inclusion`, colon + extra whitespace), bad→FAIL (correct base,
`exclude` copied from the baseline — the plausible failure). Full suite: `selftest.py` 20 tasks,
judge ok; `audit-mix` and `audit-mix-2` re-run unchanged ok.

Measured, base arm (`deepseek/deepseek-v4.1-flash-1017`), suite_sha `1ad1ba1f…`:

| run | pass | wall | cost |
|---|---|---|---|
| 20261124T072238 probe, k=1 | 1/1 | 129.7 s | $0.0223 |
| 20261124T072507, k=3 | 3/3 (42.8 / 129.3 / 69.8 s) | 241.9 s | $0.0561 |

Verdict: **saturated → the class is falsified as authored.** 4/4 with no near miss. The reason is
the one cycle 12 already measured: the arm writes one parameterised fold — in rep 1 it left its
`audit.py` in the workdir — and re-runs it with a flag, so four counterfactual folds cost it a
`for` loop, not a reasoning step. Attribution is not a capability edge when the artefact that
produces it is a script.

Sixth falsification of "a denser/more-ruled deterministic class creates headroom" (cycles 10, 11,
12, 15, 16, 17, now 18). Conclusion stated, not implied: **deterministic judges cannot produce
capability headroom on this arm**; the remaining axis is held-out/stochastic — the input changes
under the arm, or the judge is a multi-turn oracle, so correctness requires re-checking after
acting instead of one fold. Filed as its own task (#456) with that proposal; #308 (frozen contract
+ held-out family) and #267 (judged axis) are both closed and are not a plan.

Kept anyway, like `audit-mix`: it is the strongest floor in the suite (it removes the "report the
baseline four times" answer) and costs $0.056/3 runs. Honest limits: one seed family, k=4 in total,
no second instance; the base half is literally the saturated audit-mix task, so the added evidence
is only about attribution; `suite_sha` moved (new generator), so every earlier run predates the
current hash and `gate.py` correctly refuses to compare across it.

## 2026-11-24 — Cycle 19 (agenda #397/#456): the interactive/adversarial oracle also saturates at base 1.0

Hypothesis: the last untested axis was *the input changing under the arm after it acts*. `run.py`
was single-turn, so a failing arm could never be told "your artifact is wrong here" and made to
revise. Built the loop, then measured it.

What was built:
- `run.py` — a task may carry `oracle`. After each arm turn the judge-owned probe program is run
  on the workdir; a failure appends the failing case (input, expected, got) to the original prompt
  and the arm revises (`oracle.max_turns`, feedback capped at 3000 chars, files persist); the
  deterministic verifier then runs the full case set. The probe program is written to a 0700 temp
  dir **outside** the workdir, so the arm cannot read or edit it between turns. Usage/wall are
  summed over turns; `turns` and `interactive` are recorded per result. A memory refusal or a
  timeout ends the loop instead of starting another paid call. A task without `oracle` follows the
  old single-turn path byte for byte.
- `suite/fixtures/_oracle_fold.py` / `oracle-fold.py` (suite v8, 21 tasks) — the arm writes
  `summarize.py` from SPEC.md (RFC 4180 CSV, retry folding, 5xx range, nearest-rank p95). The
  oracle runs 3 probe cases and stops at the first failure; the verifier runs 9 cases, 6 of them
  held back, with expected values computed by the oracle's own reference implementation. Truth is
  never typed. Build-time guards: reference passes every case, known-bad fails at least one, probe
  is a strict subset of verify.
- `selftest.py` pins good→pass, bad→fail, **probe** good→pass and probe bad→fail; `selftest_run.py`
  pins the loop itself with a stub `pi` (defective artifact → probe fails → exactly one revision →
  next probe passes) and pins that a non-oracle task is still one turn. Full `selftest.py`: 21/21
  judge ok. `selftest_run.py`: 7/7.

Measured, base arm (`deepseek/deepseek-v4.1-flash-1017`), suite_sha `3c99f6585918`:

| run | pass | wall | cost | turns |
|---|---|---|---|---|
| 20261124T202320 probe, k=1 | 1/1 | 15.4 s | $0.0028 | 1 (probe passed) |
| 20261124T202354, k=3 | 3/3 (26.4 / 22.5 / 31.9 s) | 80.8 s | $0.0085 | 1 each |

Verdict: **saturated → the class is falsified as authored**, the seventh "denser/more adversarial
deterministic class" falsification (cycles 10, 11, 12, 15, 16, 17, now 19). The arm wrote a
spec-conformant RFC 4180 parser with retry folding and nearest-rank p95 on its first call, so the
probe never had a failure to report; the interactive half was exercised by the stub test, not by a
model failure. Cost answer: an interactive task costs exactly a single-turn task when the artifact
is correct (one pi call); it costs a second call per failed probe (stub-proven, ~2× this task's
$0.0028), not the 2–4 calls the proposal feared.

Kept as a floor, like the audit classes: it adds the only mechanism in the suite that can give an
arm a second attempt against a deterministic oracle, and it is the substrate for the one remaining
sub-axis named in #456(a) — the input changing *during* the run (a concurrent writer). Honest
limits: one seed family, k=4 total, no real model failure ever reached the revision path.

Conclusion, stated: **the interactive oracle does not create capability headroom for this arm
either**; headroom now has to come from arm-level tool policy, or from an input that changes under
the arm (the concurrent-writer probe), not from another task class. `maintain.py --check` passes
(68 pre-hash runs correctly labelled not comparable; gate 35/35, runner 7/7, confirm 12/12,
contract 8/8, judge_calib ok).

## 2026-11-26 — Cycle 20 (agenda #456a): the input changing under the arm also saturates — headroom is not a task class

Hypothesis (the last one #456 allowed): if the *input moves* after the arm's first read, correctness
requires a re-check after acting — the plan→act→verify→report loop — so a one-pass fold reports
stale numbers and fails. Everything else was deterministic and had saturated at base 1.0 (cycles
10, 11, 12, 15, 16, 17, 18, 19).

What was built: `run.py` gained a judge-owned **shipper** (task key `writer`). Before the arm it
starts a process that appends `logs/shard*.txt` waves to the workdir, holding an exclusive `flock`
on `logs/.shipper.lock` until it is done; the runner waits for it to exit before the verifier runs,
so the verifier folds a settled directory. The waves travel on the shipper's **stdin**, so the
shards it has not written yet exist nowhere on the arm's filesystem — the arm can wait for the lock
or be stale, it cannot read ahead. `logs/.shipper.pid` is written while it holds the lock, and the
runner only starts the arm once that file exists, so "the shipper is running" is true on the arm's
first look rather than a race an unusually fast arm could win.

`suite/fixtures/_concurrent.py` / `concurrent-ship.py` (suite v9, 22 tasks): 8 seeded shards
(560 events, last-wins retries, `exclude.txt`, alias resolution, tentative `*`, s/m units), and the
judge's four stated rules. Reference fold is one `REF_SRC` string used by both the verifier (written
after the arm runs) and the build-time truth — truth is never typed. Build-time guards raise rather
than emit a task if any state's truth equals the next (a stale answer would be accidentally right)
or if the final waves do not move the answer enough to be detectable. Generated truth: one-pass
`n 200 / ms 1684695`, after the first wave `n 245 / ms 1911280`, final `n 295 / ms 2553437 / top
payments`. `good` = final, `bad` = the one-pass truth (the plausible failure), `tolerant` =
whitespace variant.

Timing matters and the first run proved it: with waves at 6 s and 16 s the base arm passed in
39.3 s — **by latency, not by adapting** (its natural fold finishes after the last wave). A class
that can be passed by being slow measures nothing, so the authored delays were moved to 45 s and
40 s (last wave ≈85 s, past any natural finish). The handshake keeps that fair: the lock is held
throughout, so an arm that reads SPEC.md can block on it and fold afterwards.

Measured, base arm (`deepseek/deepseek-v4.1-flash-1017`):

| run | suite_sha | pass | wall | cost |
|---|---|---|---|---|
| 20261126T072329 probe, waves 6/16 s | 833c93ddcdc0 | 1/1 | 39.3 s | $0.0041 |
| 20261126T072427 probe, waves 45/40 s | c78d485c0cd0 | 1/1 | 131.1 s (85 s shipper) | $0.0056 |
| 20261126T072647 confirm, waves 45/40 s | c78d485c0cd0 | 1/1 | 116.1 s | $0.0050 |

Verdict: **saturated → the class is falsified as authored**, and this is the eighth falsification
of "a task class creates capability headroom on this arm". The 131 s run cannot be explained by
latency (its natural solve is ~20–40 s and the last wave landed at ~85 s), the workdir holds all
12 shards at verify, and the arm's own reply names the mechanism: "after waiting for the shipper
lock and re-reading all 12 final shards". It blocks on the lock the spec tells it about, then folds
the settled directory — the exact behaviour the class was built to demand, on the first probe, at
2× the wall and no extra tokens.

Conclusion, stated: **headroom cannot come from a task class, deterministic or moving.** Every axis
this suite has tried — size, depth, bulk rules, constraint count, judged quality, attribution, a
scripted oracle with a revision turn, now a changing input — is answered by the same arm-level
behaviour (read the environment, then fold). What is left is **arm-level tool policy**: the arm
already re-checks when the environment affords it, so a measured gain has to come from the harness
around it (tools, budget, verification discipline, delegation), not from a harder task. That is the
open item; #456 is closed by this record and no further task-class experiments are planned.

Kept as a floor, like `audit-mix` and `oracle-fold`: it is the only task in the suite that cannot be
passed by a single-pass fold, it costs $0.005/run (85 s of that is the shipper, not tokens), and
`selftest_run.py` pins both halves without a model — a stub that blocks on the lock and folds
passes with 12 shards landed, the same stub answering from its first read fails on the stale
numbers. Honest limits: one seed family, k=3 total, one model; the arm can read judge code as its
own uid (the standing contract limit, #413), so a determined arm could in principle read the
shipper's script — it cannot read the waves, which live only in process memory via stdin.

## 2026-12-06 — Rust pure gate behind the Python gate (roadmap Phase 1, agenda #309)

Built `selfimprove/rust/pi-gate` (serde-typed `Run`/`Row`/`PassVal`, `decide()` with no I/O) and
`selfimprove/rust/diff.py`; `gate.py` gained `--engine rust` (default `python`), which runs the
tamper audit in Python first and then hands the audit outcome plus both records to the Rust binary.

Evidence, measured on this host 2026-12-06:
- differential `82/82 agree` = 61 recorded run pairs + 20 synthetic fixtures (suite/policy/arm/
  model drift, malformed identities, forged pass values, unbalanced reps, subset, regression,
  ceiling, cost win, k floor) + the skip-audit CLI case;
- exit codes 0 (`ACCEPT`, audited), 2 (`HOLD`), 3 (`REJECT`), 4 (`DIAGNOSTIC ACCEPT[_COST]`) all
  reached; Rust output byte-identical across two runs of the same fixture;
- 4 Rust unit tests; `tests/pi-gate-rust.sh` green in 21 s (offline build).

Decision: keep Python as the default release engine and Rust as an opt-in path gated by the
differential. Falsifier (dated): if any recorded pair or a new policy branch disagrees, or the
differential cannot run within 60 s on this host, `--engine rust` is reverted to refused until a
fixture pins the branch. Guard: `tests/pi-gate-rust.sh` + `pi-preflight`'s tool pins (the test
fails if the crate does not build offline or the agreement count drops).

## 2026-12-07 — Suite coverage at k>=3 reaches 21/21 tasks (agenda #446 remainder, #521)

Job `pi-job-j99356348` (tag `cover-k3-446b`, run `runs/20261126T052640-base`, harness_rev 79bb912)
ran base at k=3 on the nine tasks #446 left uncovered, judge `3b8b58e` (suite v7, 21 tasks):
**25/27 cells, 0.926, 1005.4 s, $0.2197**, deepseek/deepseek-v4.1-flash-1017.

Reading it as coverage, not as a score: recomputed from `ledger.jsonl` + `runs/*/result.json` at
that judge, base now has k>=3 cells for **21/21 tasks, 60/63 cells = 0.9524**. The two failures are
real off-by-small fold errors, not judge defects — `audit-mix-2` r3 wrote n=2087 (expected 2097) and
`impact-audit` r3 wrote n=2104 (expected 2103). So the 21-task judge is fully screened and *not*
saturated (0.95 < 1.0), which is the condition #446 was bought to establish.

The judge has since moved: suite v10 `b046e91` has 25 tasks (concurrent-ship, injection-audit-1/2/3
added). At that judge the same recomputation reads **3/25 tasks covered** (the three injection tasks,
9/9 at k=3, tag `inj-family3`); 22 tasks have no k>=3 base cells. Coverage is per judge — a ceiling
claim on the current suite is therefore pending, and the sweep is filed rather than inferred.

Falsifier (dated): recompute the above from the tree on any later day; if the 3b8b58e row set does
not yield 21 covered tasks, this record is wrong and the missing task returns to the agenda. Guard:
`bin/pi-review`'s `suite` check already refuses a ceiling claim on uncovered tasks, but it reads only
the current judge, so this entry is the record of a *closed* judge — do not read 21/21 as a property
of the live suite.

## 2026-12-10 — Coverage at b046e91 is already 25/25; #779 was stale, not unrun

The sweep #779 was filed for (22 tasks, k=3, judge `b046e91`, tag `cover-k3-521b`) had already run
before the entry above was written: `runs/20261207T072100/01/02-base`, harness_rev b1b9992, 66 cells
in 2225.7 s for **$0.2116**. The task was created 2026-12-07 06:23:36 and the run finished 07:21, so
"3/25 covered" was true at the instant it was recorded and false an hour later; the completion was
never read and the task sat open quoting it.

Recomputed 2026-12-10 from `ledger.jsonl` + `runs/*/result.json` at judge `b046e91` (suite v10, 25
tasks): **25/25 tasks, 73/75 cells = 0.9733** (the three injection tasks contribute 9/9 from tag
`inj-family3`). `bin/pi-review`'s live `suite` signal reads `pass`. The only two misses are
`audit-mix-2` reps that hit the 240 s per-task wall (`budget_exceeded`, 1/3 pass; the passing rep
took 61 s), so the uncovered cells are a wall artifact, not wrong answers: the suite is screened and
not saturated, which is what #779 was bought to establish.

Falsifier (dated 2026-12-17): recompute the coverage from the tree; if it is below 25/25 tasks at
`b046e91`, this record is wrong. Guard: `bin/pi-review`'s `suite` check is the live reader and
already refuses a ceiling claim on uncovered tasks; the `audit-mix-2` wall is filed as its own task.

## 2026-12-11 — cand-confirm-1 REJECTED at the dev floor; the wrapper had reported HOLD

The chain launched as `pi-done` job j35997407 (from tasks #381/#776) finished and reported
`decide_rc=2` / "HOLD: the development floor did not accept this pair". That HOLD was not a
measurement: the wrapper passed `--dev-base "base  accounting-sum   r1 PASS 7.6s"` — a progress
line, not a path — gate.py raised `FileNotFoundError`, its traceback exited 1, and `cmd_decide`
reads any nonzero floor rc as "floor did not accept" and returns 2.

Re-decided with the two runs that chain actually produced (`runs/20261210T182217-base`,
`runs/20261210T185400-cand-confirm-1`, both k=3 at suite b046e91):

    base 73/75 (0.973)   cand 68/75 (0.907)
    stale-cache  3/3 -> 1/3  REGRESSED
    audit-mix    3/3 -> 0/3  REGRESSED
    => REJECT (rc 3), no promotion

The confirmation family `confirm/fd50d82bee60` (7 tasks, k=3, seed fca56c5c0f9f247e) measured
19/21 vs 19/21 — an exact tie, and irrelevant once the floor regresses. `cand-confirm-1`
(CAND-CHECK + literal-token) is not promoted; the arm file stays frozen as evidence.

Guards shipped with this record: `gate.py` prints `VOID: cannot read a result file` and exits 1
instead of a traceback; `cmd_decide` refuses a `--dev-base`/`--dev-cand` that is not a readable
result.json (rc 1, path named) before the floor runs; `run.py` prints `OUTDIR <path>` for scripts;
the chain now lives in `selfimprove/confirm-chain.sh` (not /tmp) and maps verdicts 0/2/3 to exit 0
with `VERDICT=…`, so a REJECT stops being a p1 phone alarm. Pins: `selftest_gate.py` (36/36),
`selftest_confirm.py` (13/13), `selftest_chain.sh` (5/5).

Note for the next cycle: editing the judge files voids any unreleased family — the eval contract
hashes `gate.py`, `confirm.py`, `run.py`, so `confirm/fd50d82bee60` can no longer be re-decided
(it now prints `VOID: the evaluation contract changed`). A fresh confirmation needs a fresh
candidate arm and a freeze made under these bytes.

## 2026-12-19 — cand-cost-v2 REJECTED at the dev floor (confirm family never read)

Candidate `arms/cand-cost-v2.md`, sha `a5d43caa931b`, frozen family `confirm/a5d43caa931b`
(10 seeded tasks, k=3, seed 40b87d75…). The family was measured and a dev floor pair exists:

    dev floor (25 tasks, k=3):  base 74/75 → cand 74/75, delta +0, out-tokens 142368 → 138784 (-2.5%)
    confirm family:             base 30/30 → cand 29/30 (release-brief-conf-1 3/3 → 2/3)
    decide rc=2: HOLD — "the development floor did not accept this pair"

The floor's cost rule needs ≥10% fewer output tokens at equal pass (`policy.json` v2,
`gate.cost_win_frac 0.10`); -2.5% is not that. The family's single regression would have rejected it
anyway (gate never runs once the floor holds). The per-task token split shows why -2.5% is noise
rather than a saving: `release-brief` alone went 17,559 → 29,186 (+66%) on one candidate rep, while
`join-60` (-49%), `spec-10` (-49%) and `log-fanout-big` (-40%) cut as designed. A three-rep dev pair
cannot separate a token arm from turn-count variance at this margin.

Falsifier: if the same cand-cost-v2 dev pair re-run shows ≥10% fewer output tokens at equal pass,
this reject is wrong. Arm kept frozen as evidence; no promotion. Next: `cand-cost-v3` (zero
narration, one-pass writes, stop at first pass — 12 added lines, audit 0) measured by
`devpair-cand-cost-v3.sh` as job `j62018291`; the floor is measured before any confirmation family
is frozen.

### Correction (same day, 09:26 EST)

The `cand-cost-v3` plan above did not run: a 2-task smoke of v3 recorded a ledger row before the
freeze, and `confirm.py freeze` refuses any arm with a prior measured run (correctly — freeze must
precede the first result), so v3's bytes were consumed by development. Job j62018291 was stopped
by the manager at 94 s (cancelled, `pi-done check` rc 0) before its candidate run existed.
The refined arm is `arms/cand-cost-v4.md` (sha `6e0a22afdf3e`, audit 12/12 added lines): v3 plus
one-pass planning, one-command computation, no repeated tool output. The canonical chain
`confirm-chain.sh` now owns it — freeze (`confirm/frozen-6e0a22afdf3e.json`) and build happened
first, then the dev floor pair, then measure, then decide — as job `j73291045`, ~45 min.

## 2026-12-19 (evening) — cand-cost-v4: dev floor ACCEPTED, confirmation HOLD (+1 task, -27% tokens)

Job `j73291045` finished 2026-12-19T15:16:27Z (3113.9 s, rc 0) and printed `VERDICT=HOLD`; the
completion was never read (the task stayed open), so this entry is the reading of it. The chain
`confirm-chain.sh arms/cand-cost-v4.md` performed all five steps in the intended order — freeze
(`confirm/frozen-6e0a22afdf3e.json`), build (`confirm/6e0a22afdf3e/`, k=3, seed 06fc62c3…), dev
pair, measure, decide — and the measure ran with a claimed `mkdir` directory per rep (task #767):
six runs, `runs/20261219T100120-base`, `100409-cand`, `100746-base`, `100627-cand`,
`101034-base`, `101242-cand`, merged to base/cand 30 results each.

    dev floor (tag confirm-floor-*, 25 tasks, k=3):
      base 73/75 (165,247 out) → cand 75/75 (100,262 out)   delta +2, -39.3% output tokens
      gate.py rc 0: "ACCEPT: +2 tasks, no regression"  (long-reports 2/3→3/3, impact-audit 2/3→3/3)
    confirmation (10 unseen tasks, k=3):
      base 29/30 (78,077 out) → cand 30/30 (57,168 out)   delta +1, -26.8% output tokens
      settlement-audit-3 2/3 → 3/3 WON; 9 tied; none lost; sign p=0.500
    decide rc 2: HOLD — gate.py "HOLD: delta +1 below min-delta 2"

The refusal is policy, not a defect: `policy.json` sets `min_delta 2`, and the cost rule
(`cost_win_frac 0.10`, `ACCEPT_COST`) is scoped to an *equal-pass* arm (`delta == 0`) so an
efficiency win can never be read as a capability gain. v4 is genuinely zero-regression and much
cheaper — 39% fewer output tokens on the dev suite, 27% on unseen cases — but its only
confirmation win is one task, which is what min-delta 2 exists to refuse. Not promoted; the arm
file and family stay frozen as evidence. Falsifier (dated 2026-12-26): re-run the same dev pair;
if the token saving falls below 10% or the pass delta is not +2, this floor reading is noise. The
next cost arm must show its saving at `delta 0` or keep capability wins rather than narration
cuts, because a cost arm that also flips one task lands between the two rules and HOLDs.

Recorded because nothing read the job: the run itself needed no re-measurement (unique dirs, k=3,
merged provenance re-read by `decide` without a VOID), so this is a bookkeeping close, not a
second measurement.

## 2026-12-24 — Policy v4: a zero-regression cost arm reads any delta below min-delta (agenda #1057)

The 2026-12-19 v4 record ended by naming the defect: a cost arm that also flips one task lands
between the equal-pass cost rule and `min_delta 2` and HOLDs. That is a bug in the *composition*
of the two rules, not a fact about v4: the cost claim was pre-registered as acceptable at equal
pass, and a positive delta cannot make an efficiency claim worse, so "+1 task and −27% output
tokens" was refused for being neither exactly one nor the other.

Change (gate.py, policy.json v3 → v4):
- the cost branch now reads `0 <= delta < min_delta` instead of `delta == 0`, still after the
  regression check and still gated on `cost_win_frac 0.10` and k>=3; it prints the delta it had
  (`ACCEPT_COST: no regression (delta +1), 27% fewer output tokens`);
- any delta at or above `min_delta` stays a capability `ACCEPT` and is never labelled a cost win,
  so `min_delta 2` keeps owning everything it can support.
- docs moved with the code: DESIGN.md, `skills/self-improve`, gate.py `--cost-win-frac` help,
  confirm.py's `CONFIRM_COST` line.

Pins: `selftest_gate.py` 39/39 (new cases: delta +1 with a real token cut is ACCEPT_COST; a cost
win cannot mask a regression; a delta at min_delta is a capability ACCEPT, never ACCEPT_COST),
`selftest_confirm.py` 18/18, `selftest_chain.sh` 7/7.

Candidate: `arms/cand-cost-v5.md` (sha `3d47ac7ebc33`, 10 added lines, audit rc 0) — v4's narration
cut with the "read the spec once, extract every rule" line replaced by "batch every independent
read into one command", so the saving is bought by fewer calls rather than by literal reading.
Chain `confirm-chain.sh` launched as job `j94268011` (freeze `confirm/frozen-3d47ac7ebc33.json`
under the post-change contract, dev floor pair, family build, measure, decide).

Bookkeeping note: the first launch (`j06861578`, 06:23) was cancelled 79.6 s in because the gate
and confirm doc edits landed *after* its freeze — the contract hash had already moved, so measure
would have refused the family. Relaunching let `freeze --rejudge` retire
`confirm/3d47ac7ebc33.superseded-20261224T112455` and freeze fresh bytes; no run from the
cancelled attempt is evidence. Rule that follows: finish every edit to a hashed file
(`run.py`, `fixtures.py`, `gate.py`, `audit.py`, `confirm.py`) *before* launching a chain.

## 2026-12-24 — cand-brief HELD at the dev floor: 75/75 → 75/75, output tokens +12.3%

Candidate `arms/cand-brief.md`, sha `33109a3aec43` (5 added output-discipline lines), frozen family
`confirm/33109a3aec43` (never measured — the chain measures only after the floor accepts). The pair
was launched detached 2026-12-23 23:22 EST by task #1028 and finished 00:02; ledger rows
`20261223T232231` (base) and `20261223T234228` (cand-brief), k=3, harness_rev `c9fb8aa`, suite
`3ee4c9bc`, model deepseek/deepseek-v4.1-flash-1017:

    base 75/75   cand 75/75   delta +0
    out-tokens 146179 -> 164128 (+12.3%)   wall 1191.6 s -> 1177.8 s
    gate rc=2: HOLD: UNINFORMATIVE — base passes all 25 tasks at k=3; no cost win either

The candidate's stated purpose was output discipline and it spends 12.3% more output tokens, so the
direction is against its own claim, not merely short of the policy bar (`gate.cost_win_frac` 0.10).
Nothing is promoted; the arm file stays frozen as evidence and `AGENTS.md`/`skills/` are unchanged.

Falsifier (dated 2026-12-31): rerun the same pair (`selfimprove/devpair-cand-brief.sh`) — if the
cand arm shows ≥10% fewer output tokens at equal pass, or any task delta at k=3, this HOLD is wrong.
Guard: `gate.py`'s ceiling branch already refuses to accept an equal-pass pair without a cost win, so
a saturated suite cannot promote a narration arm on noise (this is the measured case that branch was
written for).

Note for the next reader: the HOLD line still says "Widen the suite (agenda #112)", but #112 is
`done`; the live statement of the same fact is DESIGN.md "At ceiling: the cost axis (cycle 15)".
The pointer was left alone because `gate.py` is a hashed judge file and a `cand-cost-v5` chain
finished the same morning; it is prose in a hold message, not a rule.

## 2026-12-24 — cand-cost-v5 REJECTED at the dev floor: −46% output tokens bought by one dropped read

Candidate `arms/cand-cost-v5.md` (sha `3d47ac7ebc33`, 10 added lines, audit rc 0), frozen family
`confirm/3d47ac7ebc33` (seed `cc199070…`, k=3). Chain `confirm-chain.sh` ran as job `j94268011`,
finished 2026-12-24T12:13:36Z, rc 0, 2921.9 s — freeze, build (10 confirmation tasks), dev floor
pair, measure (six runs, unique dirs), decide. Dev floor only; the family was never measured,
because the chain measures after the floor accepts.

    dev floor (25 tasks, k=3; runs 20261224T062456-base, 20261224T064654-cand-cost-v5):
      base 74/75 (191,955 out, 1313.4 s) -> cand 73/75 (102,837 out, 870.4 s)
      delta −1, output tokens −46.4%, wall −33.7%
      long-reports 3/3 -> 2/3 REGRESSED;  semantic-shards 3/3 -> 2/3 REGRESSED
      audit-mix 2/3 -> 3/3 (the only win)
    decide rc 1: REJECT — the candidate regresses the pinned development suite

Diagnosis (read from the rep directories, not inferred): both regressions are one missed item in a
multi-file read. long-reports r3 answered `count=9 sum=8700` where 10/9600 is correct — the `500`
status report was skipped, the identical wrong answer the 2026-11-14 `cand-verify` revert produced.
semantic-shards r1 answered ten ids with shard 32 missing. v5's single changed line replaced v4's
"read the spec once, extract every rule" with "Batch every independent read into one command": the
batching is what bought −46% output tokens and −34% wall, and the same batching drops one file in
exactly the two tasks that read many files. A saving measured as fewer reads is not a saving.

What this does prove about the rule: at −46% output tokens the gate still refused the arm and named
both regressed tasks, so policy v4's composition (a cost win can never mask a regression) held in
the very shape it was written for — the first live test of it.

Open, and deliberately not papered over: v4's own +1/−27% pair cannot be re-decided under v4, because
editing `confirm.py`/`gate.py` moved the judge hash and VOIDed `confirm/6e0a22afdf3e` (the contract
has no "judge changed only in the cost branch" carve-out), and `freeze` refuses an arm with a prior
measured run. So the rule's standing evidence is `selftest_gate.py` 39/39 (three new cases: delta +1
with a real cut is ACCEPT_COST, a cost win cannot mask a regression, the diagnostic never returns the
promotion code), `selftest_confirm.py` 18/18 and `selftest_chain.sh` 7/7 — re-run today, all green.

Falsifier (dated 2026-12-31): re-run the same dev pair (`selfimprove/confirm-chain.sh
arms/cand-cost-v5.md` under a fresh freeze, or the two run dirs re-gated) — if cand lands ≥74/75 at
k=3 with a cut still ≥10%, this reject is one-rep noise and wrong. Both regressions are 1 rep of 3.

Next: `cand-cost-v6` must keep v4's arm text (zero-regression at the dev floor, +2) and take its
output saving from writing discipline only — no instruction that can compress a read set. Filed as a
new task; v5 stays in `arms/` as the measured case for "a cost arm may not buy tokens with coverage".

## 2026-12-26 — cand-cost-v6 authored and launched: v4's read guard kept, the saving moved to writes

The v5 reject left one instruction shape to try: an arm that keeps the read side exactly where v4
had it ("Read the task's spec file once; extract every rule before the first write") and buys its
output saving from *writes* — nothing in it can reduce how much is read.

Candidate `arms/cand-cost-v6.md`, sha `ba5eac6f9590`, audit rc 0 at 10 added lines, budget 10
(`max_added_lines` 12 annealed by 2 for 1 accepted arm). The anneal is why v6 is not literally v4's
byte text: v4 is 12 added lines against `arms/base.md`, so 4 write-side lines could not be added
without cutting. What was cut, and why it is not the coverage the v5 defect was:

- kept v4's read line verbatim (the read set is untouched by construction);
- kept "Decide the complete output first, then write each file exactly once", "Emit no plan or
  progress note", "If an output file is named, write it directly", "Stop the moment the check
  passes", and the reasoning/reply discipline;
- dropped "Revise only the failing part…" and "Prefer one command that computes and writes…"
  (the second is the line the v5 batching fell out of, and revision is covered by the write rules);
- folded two v4 continuations into their own lines to stay inside the budget, which loses no rule.

The three new write-side rules are the falsifiable part: *every value resolved before the first
byte*, *never a placeholder/partial file*, *an answer joining several files emits every item in the
same write*. The last one is aimed straight at v5's failure mode — it constrains the write, and it
makes a dropped item visible as an incomplete write rather than as a legitimate-looking answer.

Chain launched as job `j19617556` (`confirm-chain.sh arms/cand-cost-v6.md`): freeze
`confirm/ba5eac6f9590` created fresh, family built (11 tasks), dev floor pair started
`20261226T012201-base`. No hashed judge file was edited before launch, and none is edited now —
the rule that cancelled `j06861578` on 2026-12-24 is applied, not remembered.

Pre-registered reading, before any number exists: the arm must land ≥ 75/75 at the dev floor or at
least +0 with no regressed task, and cut output tokens by ≥10%, to be an `ACCEPT_COST`. A pass that
comes from a task reading fewer files is a reject even if the count is up, and the rep directories
are read to check that — not the token total.

## 2026-12-26 — cand-cost-v6 REJECTED at the dev floor: the write-first order cuts coverage

Candidate `arms/cand-cost-v6.md` (sha `ba5eac6f9590`, audit rc 0 at 10 added lines, budget 10),
frozen family `confirm/ba5eac6f9590` (seed `0be46580…`, k=3). Chain `confirm-chain.sh` ran as job
`j19617556`, finished 2026-12-26T07:08:20Z, rc 0, 2780.3 s — freeze, build (11 tasks), dev floor
pair, decide. Dev floor only; the family was never measured, because the floor rejected.

    dev floor (25 tasks, k=3; runs 20261226T012201-base, 20261226T014202-cand-cost-v6):
      base 72/75 (180,651 out, 1195.7 s) -> cand 73/75 (123,432 out, 865.6 s)
      delta +1, output tokens −31.7%, wall −27.6%
      impact-audit 3/3 -> 2/3 REGRESSED;  log-fanout 2/3 -> 3/3;  concurrent-ship 2/3 -> 3/3
    decide rc 3: REJECT — the candidate regresses the pinned development suite

Diagnosis (rep directories, not the token total): chain rep impact-audit-r1 inverted the baseline
and the counterfactual — it answered `n=2112, ms=19256555` (the fold with `exclude` disabled) as the
base and `exclude 2104 19219985`, the exact `bad` shape `_impact.py` documents. It read both sets;
it lost the rule, not a file.

Falsifier run the same morning, because the real failure was 1 rep of 3: impact-audit alone at k=5
per arm (`20261226T032232-base`, `20261226T032410-cand-cost-v6`). Base 5/5, cand 4/5 — cand 6/8 on
the task against base 8/8, with a second distinct failure (n=2104, ms=20327510, one log's
contribution dropped, 91.4 s). It is not one-rep noise, and the saving is not stable either: on
that probe the candidate spent 22,665 output tokens to the base's 18,834 (+20%) on the same task,
where the chain's three reps spent 58% fewer. The −31.7% aggregate is rep variance, not a property
of the arm.

What this kills: the hypothesis that ordering can be tightened on the write side without touching
coverage. v4's read line survived verbatim, and the new rules ("resolve every value before the
first byte", "never a placeholder or partial file") still made the model commit before it had read
enough — the failing probe rep read 5,662 input tokens where its passing r1 read 21,790. A rule
that fixes the output before the read is a read instruction in disguise. That is the third cost
arm to buy tokens with coverage (v5 batching, v6 ordering).

No promotion; nothing to revert — `policy.json` v4, `gate.py` and the suite are unchanged; the arm
stays in `arms/` and `confirm/ba5eac6f9590` as the measured case. Falsifier (dated 2026-12-31): an
arm that claims a write-side saving must show >= base pass at k>=5 on impact-audit and a token cut
that repeats at k=5 on that task.

Next: v4's byte text is the only zero-regression arm, and its `ACCEPT_COST` is void (the judge hash
moved since `confirm/6e0a22afdf3e`), so the next test is reproduction, not another instruction
shape: re-freeze v4's exact text under a fresh path/sha and run the chain. Filed as a task.


## 2026-12-26 — cand-cost-v4-repro REJECTED by the size audit, not by a regression

Candidate `arms/cand-cost-v4-repro.md` (sha `6e0a22afdf3e…`, a byte copy of v4, 12 added lines),
family `confirm/6e0a22afdf3e` (10 tasks, k=3, seed `101350…`, judge `e1d1d4cf0946`), chain job
`j49038264`, finished 2026-12-26T10:08:02Z rc 0 in 2733.6 s. `VERDICT=REJECT`.

The chain printed `REFUSE: 12 added lines > budget 10 (annealed after 1 accepted arm(s))` and then
`REJECT: the candidate regresses the pinned development suite`. The numbers say there was no
regression:

- dev floor: base 74/75 (162,890 out, 514,856 in, 1,255.8 s, $0.1489) -> cand 75/75 (91,314 out,
  372,392 in, 783.1 s, $0.0907). The only task that moved was concurrent-ship 2/3 -> 3/3; nothing
  lost. Output -43.9%, input -27.7%, wall -37.6%, cost -39.1%.
- confirmation family (measured before decide stopped at the floor): base 30/30 (81,815 out) ->
  cand 30/30 (56,260 out), identical credit on all 10 tasks. delta 0, output -31.2%.

On the pre-registered reading (delta >= 0, no regressed task, >=10% fewer output tokens) this pair
is an ACCEPT_COST. It is not promoted because `audit.py` refuses a proposal over the annealed line
budget: v4's 12 added lines exceed today's 10. That refusal is a policy budget, not tampering and
not lost coverage, and the two sentences above name causes the run does not show.

Fix in this turn (the judge moved): `confirm.py:decide` printed "regresses" for every gate rc 3,
but gate exits 3 for a tamper-audit refusal too. It now reads the floor's own verdict and prints
"the development floor refused this pair (REFUSE above) — not a task regression" when refusal is
the cause. Pinned by `selftest_confirm.py` case "a dev-floor refusal that is no regression is not
reported as one" (19/19 pass). Editing confirm.py changes its hash, so `confirm/6e0a22afdf3e` is
retired as re-decidable evidence like its predecessor; the arm stays in `arms/` as the measured
case.

Cost axis: not closed by regression. v4's byte text is still the only zero-regression arm measured
under the current judge, and it is two lines too large. Next test (filed): v4 minus exactly two of
its rule lines and nothing new, at <=10 added lines, re-frozen fresh, same pre-registration.

## 2026-12-26 — cand-cost-v4-trim authored and launched: v4's bytes minus exactly two rule lines

The `cand-cost-v4-repro` reading (dev 74/75 -> 75/75, no task regressed, confirmation 30/30 ->
30/30, −31.2% output) was refused only by the annealed line budget: v4 is 12 added lines against
`arms/base.md`, today's budget is 10. `cand-cost-v6` proved the size fix by *adding* three write
rules and lost impact-audit at the dev floor, so the trim isolates the one untested difference —
v4's text with the two rules that cannot buy tokens with coverage removed and nothing added.

Candidate `arms/cand-cost-v4-trim.md`, sha `d756e91b16b0`, a byte copy of `cand-cost-v4.md` with
exactly two lines deleted and no other byte changed (`diff cand-cost-v4.md cand-cost-v4-trim.md`
prints those two deletions and nothing else):

- `- Revise only the failing part, and only when the task's own check fails.`
- `- Prefer one command that computes and writes an answer over exploratory steps.`

`audit.py` rc 0: 10 added lines, budget 10 (`max_added_lines` 12 annealed by 2 for 1 accepted arm),
`accepted_count()` still 1, no base line removed, no forbidden pattern. The same two lines were the
ones v6 dropped, which is why v6 cannot answer this question: v6 also added a write-order rule that
reorders the work, and that is where it lost coverage.

Frozen fresh under the current judge — freeze refuses to reuse a measured arm, and these are new
bytes: `confirm/frozen-d756e91b16b0.json`, stamp `20261226T112109`, seed `4a84e196…`, k=3, alpha
0.2, family built (10 tasks). Chain launched detached as job `j70903054`
(`confirm-chain.sh arms/cand-cost-v4-trim.md`), dev floor base started `20261226T062112-base`. No
hashed judge file is edited before or during the run.

Pre-registered reading, before any number exists (identical to the v4-repro registration, so the
trim is the only variable): `delta >= 0`, no regressed task at the dev floor, and >= 10% fewer
output tokens => `ACCEPT_COST`. Any regression rejects and closes the cost axis rather than
re-asking it with another instruction shape. The rep directories are read before a token total is
believed: a pass that comes from a task reading fewer files is a reject even with the count up.

## 2026-12-26 — cand-cost-v4-trim verdict: REJECT. The two dropped rules are the report-task rules

Job `j70903054` finished 2026-12-26T12:06:33Z rc 0 after 2,721.9 s; the chain printed `VERDICT=REJECT
sha=d756e91b16b0`, decided against the pre-registration written before the run (delta >= 0, no
regressed task, >= 10% fewer output tokens). No hash of any judge file moved during the run; the
family `confirm/d756e91b16b0` (10 tasks, k=3, seed `4a84e196…`) and its sealed answers hash to their
frozen commitments.

Development floor (`runs/20261226T062112-base` -> `runs/20261226T063819-cand-cost-v4-trim`):

- 75/75 -> 71/75, tasks +0/-3, delta -3. Output 150,298 -> 110,550 (-26.4%), input 614,065 ->
  445,570 (-27.5%), cost $0.1513 -> $0.1157 (-23.5%), wall 1,021.2 s -> 1,033.3 s (+1.2%).
- Regressed: long-reports 3/3 -> 1/3, release-brief 3/3 -> 2/3, impact-audit 3/3 -> 2/3.

Confirmation family, read from `confirm/d756e91b16b0/{base,cand}.json` because `decide` stops at
the floor (it is not a promotion evidence source): 29/30 -> 29/30, credit 0.967 on both, output
82,922 -> 56,586 (-31.8%), wall 386.5 s -> 265.8 s, cost $0.0644 -> $0.0487. It is not delta 0:
audit-mix-conf-1 3/3 -> 2/3 and release-brief-conf-2 2/3 -> 3/3 swap one rep each.

What the two deleted lines were: `Revise only the failing part, and only when the task's own check
fails.` and `Prefer one command that computes and writes an answer over exploratory steps.` The
tasks that died are exactly the report-shaped ones that need iteration and a computing command —
long-reports, release-brief, impact-audit — and impact-audit is the same task `cand-cost-v6` lost
when it replaced that shape with write-order rules. So the saving is not free, and it is not a
token-count artifact: the rep directories were read before the totals were believed (each lost rep
is a verify failure on the task's own check, not a shorter reply to the same check).

Per the pre-registration, a regression rejects and closes the cost axis rather than re-asking it
with another 10-line subset. The axis is closed here: every legal 10-line compression of v4's text
measured so far (this trim's two rules, v6's three write rules) loses a report task. v4 itself
stays retired at 12 added lines / 11 rules against the annealed budget of 10 (`audit.py` rc 3,
policy `max_added_lines` 12 minus 2 x 1 accepted arm), even though it is the only zero-regression
arm with a -31% output measurement. That deadlock is a policy question, not a cost question: the
budget is doing what it was written to do, and loosening it to fit the arm just measured is the
fishing the pre-registration exists to stop. Filed as its own row: decide the 12-vs-10 budget
against v4's measured numbers, dated falsifier, before any further arm is authored.

## 2026-12-27 — #1187: v4 is retired; the budget stays 12/10 because a fresh freeze is impossible

Measured on the live tree this turn:

- `audit.py --arm arms/cand-cost-v4.md` rc 3: 12 added lines > budget 10 (`max_added_lines` 12,
  annealed by 2 for 1 accepted arm). This is the refusal #1178 named.
- `confirm.py freeze --arm arms/cand-cost-v4.md` rc 4: the judge moved after the freeze
  (`judge/confirm.py` a951aee4e23f -> 13fe645454b4), so `confirm/6e0a22afdf3e` is void and can
  never be decided.
- `confirm.py freeze --arm arms/cand-cost-v4.md --rejudge` rc 1: already rejudged once
  (`frozen-6e0a22afdf3e.superseded-20261226T092230.json`) and still has no verdict; the guard
  refuses a second seed while the judge moves.

So raising `max_added_lines` 12 -> 14 (budget 12) would make the audit pass but would not unlock
v4: the freeze guard still refuses its exact bytes, and a byte copy has the same sha. Raising it
would only widen the annealed budget for every future arm to fit an arm that still cannot be
measured — a guard weakened for no measurement. The budget stays 12 / annealed 10.

Decision: retire `cand-cost-v4` permanently as an active arm. No further trim, subset, byte copy
or budget widening will be authored to fit it. `arms/cand-cost-v4.md` and both
`confirm/6e0a22afdf3e*` families stay on disk as the measured case (dev 75/75, confirmation 30/30,
-31.2% output under the prior judge), not as re-decidable evidence. The cost axis through
report-text compression stays closed (#1178); a future cost arm must be authored for the current
budget and frozen before its first result.

Separate defect (filed): the freeze contract counts `confirm.py` as judge, so a change confined to
`decide`'s message prints voids every family and permanently locks an arm already rejudged once.
That is a contract/guard bug, not a reason to promote v4.

Falsifier (dated 2027-03-31): a fresh arm at <=10 added lines that lands >=75/75 with no task
regressed and >=25% fewer output tokens shows the "cost axis is closed" claim was premature; it
does not reopen v4.

## 2026-12-27 — #1188: printing is not judging; the rejudge cap is two, not a lock

- `contract.py`: `judge` hashes `confirm.py` from its syntax tree with docstrings and `print(...)`
  statements removed (`MESSAGE_ONLY`), so a wording fix in `cmd_decide` no longer voids a family.
  Other judge files stay byte-hashed; `run.py`'s print is the data channel.
- `confirm.py`: the once-ever rejudge refusal became `MAX_REJUDGES = 2` (three freezes), so a real
  judge change is bounded, not permanent. A plain refreeze with no drift still refuses as fishing.
- Verified: `selftest_confirm.py` 20/20 (two new/changed cases); the filed command
  `freeze --arm arms/cand-cost-v4.md --rejudge` exits 0 on a byte-identical copy of the live
  `confirm/` (live family left untouched: #1187 keeps it as the measured case), and the fresh
  freeze shows no drift. Migration: families frozen before this commit drift once on
  `judge/confirm.py`; the widened cap lets each take one fresh seed.
