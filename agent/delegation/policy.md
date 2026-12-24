# Delegation policy (v4.7, 2026-12-17)

How this agent decides *whether*, *what*, *to whom* and *in what order* to delegate. The prose is
the hypothesis; `delegation/ledger.jsonl` and `pi-delegate flow` are the evidence. Change a rule only
with a ledger row, an A/B run (`selfimprove/`, k≥3), or a cited paper.

Research base: `research/ai-swarm-delegation.md` (verified ids, one retraction caught) and
`research/org-delegation.md` (organizational practice mapped to agents). Short version: delegation
pays for **context isolation**, **parallelism over a verified partition**, and **independence** —
never for role-play. Output tokens are the expensive ones; children return folds, not transcripts.

## 0. The five rules everything else follows from

1. **Partition, not persona.** A dispatch is justified by a separable work item, not by a job title.
2. **One owner per artifact, one acceptance per item.** Two writers on one file is a merge conflict
   with extra steps; an item without a check is a rumour.
3. **WIP ≤ what can be integrated.** Little's law: cycle time = WIP / throughput. Four concurrent
   children is the cap; eight per fan-out is the ceiling, not a target.
4. **Contract before dispatch (Definition of Ready).** Missing ACCEPTANCE or SCOPE means not ready.
   An exploration dispatch (recon/understand/research) also names a `--plan` file and appends one
   line per step; a run that adds no line is refused as `failed` (`pi-delegate run`). A verifier's
   `pass` quotes the ACCEPTANCE line (`--criterion`), so the spec is audited rather than the child's
   narrative (Knuth cycles, `research/rr/knuth-claude-cycles.md`).
5. **Authority comes from reproduced evidence, never from an agent's name.** A fold is an address;
   the parent re-reads one reference, the verifier re-runs the command.

## 1. Delegate when (structural cues, all cheap to check)

| Cue | Why (evidence) | Agent |
|---|---|---|
| The subtask reads a lot and the parent needs a *digest* | child context dies with the task; parent keeps the fold (2510.11967; 2609.09233) | `scout` |
| One fixed rule over many independent items | item independence means zero cross-agent communication | `bulker` |
| External evidence with checkable ids | 40 abstracts would poison the parent; ids are verifiable | `scout` (evidence mode) |
| Mechanical, checkable change: named files + named command | verification converts risk into a boolean | `worker` then `verifier` |
| A claim about to be reported, authored by the judge | independence, not capability: a different family catches self-review (2609.32635) | `verifier` |
| ≥2 subtasks on **disjoint** file sets, no unowned hub file | proactive scope scheduling lifted clean integration 1/9 → 9/9 (2610.07261) | parallel `worker` + `integrator` |
| The work must be split by *phase* and one phase reverses the other | multi-agent helped extraction but hurt screening (2606.28362) | gate per phase |

**Shell-first:** if `rg`/`awk`/`jq` answers it (counts, sums, greps, joins), delegate nothing. A
30-shard aggregate was solved solo in 5–7 s; an arm told to delegate it dispatched nothing and ran
slower. Counting is not a reading problem.

### 1a. Measured agent defaults (v4, 2026-11-24) — the cell picks the agent, the floor decides whether

These three cells are no longer hypotheses: the ledger has ≥3 verified samples and no failure, so
`pi-delegate report` proposes KEEP for each and the cue table below is what the decider implements.

| cue | default agent | cell (ledger, 2026-11-24, 30 d window) | then |
|---|---|---|---|
| `patch` — a named, checkable change | `worker` | **20/20 verified**, 21 dispatches, ~1,994 out-tok/dispatch, $0.0600 total | `verifier` on the acceptance command |
| `breaking` — fuzz / break / falsify / edge cases | `tester` | **4/4 verified**, 8 dispatches (4 unverified) | fixes come back as `worker`; the panel's checker is separate |
| `breaking`+`verify` — falsify a change that shipped | `tester` | **3/3 verified**, 7 dispatches (3 expired) | not `verifier`: the job is to make the claim false, not to re-read the author's own summary |
| `verify` — confirm a claim, re-run a command | `verifier` | 0/10 verified — **MEASURE** | the independence default is unmeasured; keep it, and close the rows |
| `recon` / `understand` | `scout` | — | `worker/understand` (3/3) is a candidate, not promoted |

Two rules keep this from becoming a licence to dispatch:

1. **Promotion names the agent, not the decision.** §2's ≥10× floor still decides *whether*. The
   patch cell is the cheapest on the ledger, but 13 of its 14 single-file rows were narrow edits
   that v2 measured at 9.6× the solo wall time — the decider still answers SOLO for those, by
   design, and the ledger agreed on capability, not on cost.
2. **A disagreement is printed, not averaged.** `pi-delegate report --agreement` runs the decider
   over the task text of every verified dispatch and reports where the cue table and the practice
   disagree (12/34 to cue-routed agents, 35%, 2026-11-24; `worker/understand` → `scout` is the
   largest open gap). It is a consistency metric: the posterior still decides KEEP/DROP.

## 1b. Swarms: a bounded handoff loop, never an open one (measured 2026-11-23)

An "open swarm" as `openai/swarm` defines it is two primitives — an `Agent` and a *handoff* (a tool
that returns the next Agent) — over a stateless `run()` loop whose only shared state is the message
list, with `max_turns` defaulting to infinity. The primitives are cheap; the missing bounds are the
whole risk. `bin/pi-swarm` is the only sanctioned handoff path:

```bash
bin/pi-swarm --task "<slice>" --roster scout,worker,verifier,integrator --max-turns 4
```

Rules it enforces, and why each is a number rather than a taste:

1. **Declared roster only.** A handoff target outside `--roster` exits 2 (`stop=drift`); pre-declared
   disjoint scopes lifted clean integration 1/9 → 9/9 (2610.07261), and the roster is the same
   declaration for a conversation.
2. **Hard turn cap (default 4).** The cap hit while an agent still hands off exits 2 (`stop=cap`) —
   the runner task, not the parent, killed the loop. Injected memory cost is linear in depth, 0 at
   depth 1 → 27.6% at depth 6 (2609.23790).
3. **One dispatch per turn, read-only turns.** No shared mutable workspace *inside a swarm turn*, no
   agent creating agents: full-execution delegated harm rose 30.6% → 77.6% (2609.27900) and
   `CONCURRENCY.md` already owns the one-writer rule. Artifacts cross a swarm only as a workspace
   path (§1b.1), never as a file written by the turn itself.
4. **The close is a claim, not a verdict.** `stop=closed` means "this agent stopped handing off";
   the parent re-runs the acceptance check, because orchestrators followed a risky subagent answer
   despite contradicting evidence in 72.0% of cases (2609.32635).
5. **Typed edge, prose inside.** `HANDOFF: <name>` is ~12 tokens; natural-language coordination ate
   40–60% of the budget and a typed router gained +12.7 pp (2608.25277). The body stays prose so a
   task the graph does not fit keeps its escape hatch.

Use it when the *next reader* changes with the work (a scout's fold needs a verifier, not a
worker); use `subagent`/`pi-delegate run` otherwise — one hop is cheaper than a loop. Every turn
lands in `delegation/ledger.jsonl` because the default runner is `pi-delegate run`. Research:
`research/rr/open-swarms-how-to-use-them.md`.

### 1b.1 A shared mutable workspace is supervised or it does not exist (2026-11-23)

Parallel subagents on one task need somewhere for their slice to land, or every artifact
round-trips through the parent's context (injected memory is linear in depth: 27.6% at depth 6,
2609.23790). `bin/pi-workspace` is that place, and its three properties are what make it supervision
rather than an open bus — the same distinction the swarm digest drew when it removed one:

```bash
bin/pi-workspace new slice --agents scout,worker --ttl 900   # the supervisor names the roster
bin/pi-workspace put slice notes/x.md --agent scout --file x.md
bin/pi-workspace check slice && bin/pi-workspace close slice # seal only a clean tree -> SUMMARY.md
```

1. **A lease per path, not a convention.** A second writer exits 3; the holder is named and the lease
   age is printed. This is `CONCURRENCY.md`'s one-writer rule at agent granularity, because a
   subagent inherits its parent's session lease and would otherwise clobber a sibling silently.
2. **Every write is recorded and re-checked.** `put` stores sha256 + rev + agent; `check` re-reads
   the disk, so a plain redirect that bypasses the tool is `tampered:` (exit 1), not a silent
   overwrite. A stale lease is *reported*, never stolen: takeover needs `--takeover`, which logs it.
3. **No execution verb.** The only verbs are put/get/own/release/note/check/close. The measured harm
   in 2609.27900 was full execution rights (30.6% → 77.6%), and privilege width is the management
   bottleneck (2606.31174, 41 scenarios) — so the grant here is storage, never a shell.

`close` refuses a dirty workspace and writes `SUMMARY.md` only from a clean check; the supervisor
(the session that ran `new`) reads that file instead of the transcript. Workspaces live under
`~/.pi/agent/workspace/` (state, git-ignored) so one is never committed or published. Pins:
`tests/pi-workspace.sh` (12 cases, incl. 24 concurrent writers and 12 racers on one path). Research:
`research/rr/shared-mutable-workspace-for-subagents.md`.

## 1c. Routing signals: Inkling decides the route, the regex is the fallback, Laya advises (measured)

The three decisions — *when* (solo / delegate / window), *how* (which route), *who* (which agent) —
are made by the cue classifier in `decide()` plus the ledger posterior. **Since 2026-11-17 the 7-way
route is decided by `inkling-2-small`** (`pi-delegate route`), not by the regex: it won a 22-case
held-out set 21/22 (95%) to the regex's 9/22 (41%), with 12 discordant pairs and inkling right on all
twelve (sign test p≈2.4e-4). The rule was written before the run (`delegation/route-eval-heldout.json`
`_rule`) and every clause was met. **Laya is still not in the decider path** — it lost the only fair
comparison (25%, `delegation/route-eval.py`, 24 tasks, 2026-11-15).

| signal | Laya zero-shot | inkling-2-small | regex | note |
|---|---|---|---|---|
| 7-way route | 25% (6/24) | **79–83%** (19–20/24) | 62% (15/24) | pairs disagree on 7 cases, inkling ahead 6:1 (sign test p=0.125 — direction, not proof) |
| `visible` (window?) | 88% (21/24) | **100%** (24/24) | cue added | both positives caught, no false positive |
| `wide_reading` | 62% (15/24) | **88–96%** (21–23/24) | — | the use that pays today: raw 1M ctx, no subagent prompt |
| `splittable` | 29% (7/24) | **79–88%** (19–21/24) | — | Laya's worst gate; the model's best argument |

Held-out run, authored fresh on 2026-11-17 and never used for tuning (`route-eval-heldout.json` +
`-result.json`): 7-way **inkling 21/22 (95%) vs regex 9/22 (41%)**, identical over two runs;
`visible` 22/22, `wide_reading` balanced 0.80 (2 misses, both many-small-file bulk work),
`splittable` balanced 0.87–0.89 with **4 false positives, all on many-small-file work** (h14 h15 h18
h19: "1,200 tickets", "300 markdown files", "8 vendored libraries"). Latency p50 2.5 s / p90 8.0 s,
$0.00018 per case. The regex's failure is structured, not noise: on the held-out set it missed **all
four** `worker` cases (said solo), **all three** `parallel_workers` cases (said solo/scout), 2 of 3
`bulker` and 2 of 3 `window` — the routes where a wrong decision costs the most.

So: **the `visible` probe is the one usable Laya signal.** `pi-delegate route --laya` prints it and
suggests `pi-term` at p≥0.7; the `window` regex cue remains the decider, and a disagreement is logged,
not obeyed. The 7-way answer is printed for the record and never overrides the regex.

**Inkling's place now (the route decider, with guards):**
- `pi-delegate route "<task>"` calls `inkling-2-small` (2.5 s p50, ~$0.0002) and uses its answer as
  `route:`; the regex and its buckets are printed under it, and a disagreement says so. Guards, all
  exercised: any call error/timeout/neutralised answer (not one of the 7 routes) falls back to the
  regex and the command still exits 0; `routes.jsonl` memoises by `task_sha`, so a repeat task is
  0.2 s and offline (the first call is the only one that pays); `PI_ROUTE_INKLING=0` or
  `--no-inkling` restores the regex decider for offline work and for the local rails.
- **Not promoted:** the binary gates. `splittable` stays advisory because its held-out false positives
  are all cheap-to-fan-out bulk work — obeying it would buy parallel workers for a `bulker` job.
  `visible` is already fully caught by the regex cue plus Laya's advisory probe. `wide_reading` is
  good enough (0.80 balanced) to *suggest* `scout` on big-text work, not to override the route.
- **Wide reading / bulk typing**: where Laya was wrong by design (`splittable` 29%, `wide` 62%), one
  Inkling call on the whole text beats Laya plus a subagent prompt — a 200k-token read costs ~$0.03 at
  1M ctx. Reach for it before `laya-label` when the items are few and the cost of a wrong label is high.
- It does **not** replace `local-batch`: that rail is offline and free, and independence from cloud
  models is the point of it; Inkling is escalation residue, in the same rung as `bulker` and below it.
- The bar it cleared is the bar a `fit()` must still clear: ≥5 labels/route from `routes.jsonl`
  **and** a held-out win, with the rule written before the run. A future demotion needs the same
  evidence in reverse — `pi-review` re-runs `route-eval.py` and `--cases route-eval-heldout.json`
  and compares against `route-eval-heldout-result.json`; a held-out drop below the regex for two
  runs reverts `PI_ROUTE_INKLING=0` and files a bug (`pi-agenda bug`).

How Laya earns the route later: every `route --laya` appends to `delegation/routes.jsonl`;
`pi-delegate route-report` reports labels per route and says when there are ≥5 per option (the
`fit()` floor). At that point fit on the labels and A/B against the regex on a held-out set; a fit
that beats 54% on held-out cases becomes the decider, and only then. Until then, hybrid use (Laya
when confident, regex otherwise) measured **no gain** (54% at any threshold from 0.3 to 0.6, before
the `window` cue; the regex is 62% now).

## 1d. Targets are heterogeneous — cloud families, local rails, Laya

Delegation does not mean “the same model in a fresh context”. The roster is deliberately spread
across families, and the machine has local targets that do not pay for tokens at all.

| target | model | why this one |
|---|---|---|
| `scout` | `~google/gemini-flash-latest` | cheap long-context digest; returns refs, not bodies |
| `worker` | parent default (`deepseek-v4.1-flash`) | scoped edits; cheap output tokens |
| `verifier` | `anthropic/claude-haiku-5.5` | **different family on purpose** — independence is the value, not capability (2609.32635) |
| `integrator` | `anthropic/claude-haiku-5.5` | seam judgement after a fan-out; same family as verifier is fine here |
| `bulker` | `~deepseek/deepseek-v4-flash-latest` | one rule, many rows; the rule is in the contract |
| `tester` | `anthropic/claude-haiku-5.5` | break-it lens; read-only on product code, writes only scratch tests |
| `redteam` | `~google/gemini-flash-latest` | different family again: abuse/threat-model lens, proof-of-concept only |
| `debator` | `~google/gemini-flash-latest` (opposing side run on `anthropic/claude-haiku-5.5` via `--model`) | adjudicates a *design* choice: steel-mans both sides from numbers, names the falsifier and the decision rule. Measured 2026-11-16: 6 dispatches, $0.36, and two of three planned fixes were changed by the opposing side's arithmetic (a median-of-bimodal FAIL was an artefact; raising the brief budget was the wrong lever) |

Roster discipline, measured 2026-11-16: `bulker` and `redteam` had **never been dispatched** in the
week after they were written, and `pi-review` proposed deleting them. One real dispatch each —
bulker classifying the window's 57 agenda rows, redteam threat-modelling the text channel — found
a CRITICAL shell injection that four tester panels and six debators had not (their lenses were
correctness and design, not abuse). An unused agent is a hypothesis, not a capability: dispatch it
once on real work or delete it.

**A model change is a policy change.** The ledger posterior is per model and context bucket
(CADMAS-CTX 2604.17950); swapping a child's model silently invalidates the cell. `pi-delegate run`
resolves the agent's own model and strips inherited `PI_*` for exactly this reason.

**Local targets (this host, measured 2026-11-15):**

| rail | what it is | measured | use for |
|---|---|---|---|
| `laya` | 421M typed-decision model (choice/score/noul) | ~2 s/call warm, 0 tokens | routing hints (`visible`), bulk labelling, guard presets |
| `local-gen` | one-shot GGUF batch, no Pi harness | 0.7 s/item warm, ~22 s cold | <20 items, offline, one fixed rule |
| `local-batch` | resumable bulk + cross-model agreement gate | 620–3,700 items/h; 16/16 precise at 40% coverage (26/26 with Laya at 65%) | hundreds+ items; the escalation file is the residue for cloud |
| Pi subagent on `local/*` | the harness wrapper | **397 s for a 2-token reply** (6.9k-token prompt at ~17 t/s prefill) | **not used** — `pi-delegate run` refuses it unless `--allow-local`, and while pi-rail is engaged it hands the dispatch to `pi-delegate local` (local-batch) instead |

Rule: **local does the bulk, cloud sees the residue.** Local is for offline/unattended/free work
where the answer is checkable by agreement or a cheap rule; cloud is for judgement, verification,
formatting the local models fail, and anything the parent must trust without a second source. Never
put the parent session on a local model (the harness prompt alone is minutes of prefill). The live
list is `pi-delegate targets`; per-model spend is in `pi-delegate flow`.

## 1e. Tester panels: diversity is assigned, not assumed

The roster's testers are `tester` (functional/adversarial, technique-driven) and `redteam`
(security/abuse). A panel is 2–4 testers on **disjoint lenses**, never 2–4 copies of "test this".

Why (research: `research/tester-diversity.md`):

- Hong & Page 2004 — diverse moderate heuristics beat the best homogeneous ones, but the effect is
  conditional (2022 replication: "most of the time"). Diversity must sit **in the failure space**,
  so lenses are assigned by failure class, not by job title.
- Knight & Leveson 1986 — independently built versions fail coincidentally far above chance. Same
  model, same spec, same hints ⇒ correlated blind spots. Force *different family, different
  starting artifact, no shared findings before the merge*.
- Woolley 2010 — group performance tracks equal airtime and social sensitivity, not average
  ability. Equal budget per tester; the loudest fold does not win.
- Itkonen et al. 2007/2013 — exploratory sessions out-find scripted cases, and tester knowledge
  (a product model, not a file list) decides what gets explored. Hence the contract requires
  RISK/TECHNIQUE/ORACLE, not "review".
- Papadakis et al. ICSE 2018 — mutation score and coverage only weakly stand in for real fault
  detection; a green suite is not evidence. Testers must mutate once and prove the suite red.

Rules:

1. **Panel of one is solo work** — a second tester must have a different lens or it is a duplicate.
2. **Contract fields**: RISK AREA / TECHNIQUE / ORACLE / SCOPE / BUDGET, plus the fold shape
   (`delegation/contracts.md` §7). "Test everything" is not ready.
3. **Findings need a repro that runs twice**; unreproduced items are HYPOTHESES and are not counted.
4. **No fixing on the panel** — fixes come back as `worker` tasks; the panel's verifier is separate.
5. **Close the loop**: every finding becomes a scripted case or is dropped with a reason; the merge
   dedupes by root cause, and the panel gets one `verdict` row with unique root causes.
6. **Caps**: ≤4 testers, ≤4 concurrent (WIP rule §0.3), and the ≥10× floor still holds — a panel
   on a 3-line change is theatre.

`pi-delegate panel --target <path> --risk "<what breaks expensively>"` prints the ready dispatch
set. Routing note (measured, v4): `tester` is the default for the `breaking` cue and for a
`breaking`+`verify` task, and it is **no longer behind `worker`** — an execution cue and a break-it
cue are different jobs, so `worker` still wins when both appear in one task (patch work that also
asks for bugs). It is **not** the default for a plain `verify` (claim confirmation): there the
independence rule needs an agent that did not author the claim, which stays `verifier` until its
cell has ≥3 verified samples. Evidence: 4/4 `breaking`, 3/3 `breaking`+`verify`, $0.2109 and 211k
out-tokens across 18 tester dispatches in the 30 d window (2026-11-24). The prompt gap v4 closed:
`falsify`/`prove X wrong` matched no cue, so two dispatches a tester had already verified were
routed to SOLO or `verifier` (the two flips in the agreement run above).

### 1e.1 Measured lens yield vs solo (2026-12-04, task #111)

Design: `bin/pi-panel-yield` (scorer pinned by `tests/pi-panel-yield.sh`). Each case is a
real fix commit; the tree is `git archive <fix>^`, so the future fix commit is not readable and
the fix's own tests are absent; the defect the fix removed is the ground truth. Solo is one
free-technique tester, the panel is two assigned lenses, every dispatch gets the same 180 s /
12-tool-call budget and the same one model family (9 dispatches, $0.1233). Root causes are
deduped after the merge; a finding is real only when its repro runs twice and the promise it
names is not kept. `unique` = a root no other role found.

| role | n | roots | unique | false pos | cost | $/unique |
|---|---|---|---|---|---|---|
| solo | 3 | 6 | 1 | 0 | $0.0416 | $0.0416 |
| `boundaries` | 2 | 4 | 0 | 1 | $0.0232 | n/a |
| `oracle` | 2 | 6 | 2 | 0 | $0.0338 | **$0.0169** |
| `state` | 1 | 2 | 1 | 0 | $0.0122 | **$0.0122** |
| `recovery` | 1 | 1 | 0 | 2 | $0.0125 | n/a |

Seeded-defect recall: solo 2/3, panel 1/3. The seeded pergola axis-choice bug was missed by every
lens — each found a neighbouring floor-fallback root instead — and the jobs tie-break reached the
panel only as a HYPOTHESIS. Union of all roles: 9 of 10 judged roots.

Decision by the number: **KEEP `oracle`** (2 unique roots, 0 false), **KEEP `state`** (1 unique,
0 false, but n=1 and therefore provisional), **CUT `boundaries`** (0 unique, 1 false, every root a
duplicate of solo at $0.0232) and **CUT `recovery`** (0 unique, 2 of 3 findings false — one from
reading a future memory row as a defect in a pre-fix tree, one labelling correct admission refusal
as a finding). A blanket panel costs 1.5x solo per root and does not beat solo's seeded recall;
it earns its invoice only lens by lens. Also measured: `state`'s unique root (duplicate `notify`
rows) and `oracle`'s two (tab-truncated output text, exact-fit float dropping floors) were real.

Falsifier: n=3 in one model family is correlated blind spots (Knight & Leveson). Re-run the
harness on the next 6 cases; a lens with 0 unique roots over 6 is cut, a lens with ≥2 false
positives over 6 is cut. One silent parser would report a cheaper lens than the one measured
(INC-65), which is why the scorer, not the prose, is pinned.

### 1e.2 The falsifier applied to the next 6 changes (2026-12-17, task #733)

Cases: `828b550`, `d11cef0`, `dc5e5b9`, `5c07b6e`, `460a112`, `9426cc5` — six real fix commits in
this repo, tree = `fix^`, solo + two lenses each (18 dispatches, 120 s / 12 calls both arms,
$0.194 total, 43 findings judged by root identity against the pre-fix tree and each fix's diff).

| role | n | roots | unique | false | cost |
|---|---|---|---|---|---|
| solo | 5 | 8 | 2 (`attempts-alltime`, `suite-pins-shape`) | 0 | $0.0740 |
| `boundaries` | 3 | 6 | 2 (`gate-blank`, `said-blank`) | 0 | $0.0334 |
| `oracle` | 2 | 5 | 2 (`cooldown-flat`, `suite-pins-silence`) | 0 | $0.0287 |
| `state` | 2 | 5 | 2 (`orphan-verdict`, `reconcile-skip`) | 0 | $0.0307 |
| `recovery` | 3 | 3 | 1 (`stalled-default`) | 0 | $0.0270 |

**Falsifier result: it did not fire. No lens is cut.** Every lens produced at least one root no
other role found, and the false-positive count was 0 for all five arms — including `boundaries` and
`recovery`, whose v4.6 cut is therefore refuted on fresh cases. Two measured cautions before this is
read as a reprieve: (a) each lens ran only 3 of the 6 new cases, so its combined n with §1e.1 is
4–5, still short of the 6 the rule asks for — the remaining 3 case/lens pairs are filed as a task;
(b) a lens's unique root here is a *cheap* instrument defect once (a lint limit of 3, a blank
`--gate`), which solo and the panel only see because the areas are small. Zero false positives in
43 judged findings also means the judged bar was applied leniently: a finding was `real` when its
repro ran twice and the pre-fix code showed the promise broken, without me re-running every repro a
third time.

Harness defect found and fixed in the same run: `pi-delegate` now requires `--plan` for an
exploration dispatch, so 12 of the first 18 dispatches died with rc 1 and an empty fold (they were
scored as `n=0`, which would have reported a lens as free). `dispatch()` passes
`<role>.plan.md`; admission refusals (rc 3) also cost 4 folds and are queued with
`PI_ADMIT_DELEGATE_WAIT` on a rerun.

**Completion (2026-12-23, task #1022): the missing pairs are run, every lens is at n=6.** Seven
case/lens dispatches filled the panel out (`delegate-judge` x `recovery` + `boundaries`,
`cadence-off`/`oracle`, `agenda-gate`/`state`, `mentor-busy`/`state`, `text-refusal`/`recovery`,
`modelgate-base`/`recovery`; 120 s / 12 calls, all rc 0), 21 findings judged by root identity, all
real, artefact `delegation/panel-yield-2026-12-23.json`. The `n` column above counted folds whose
report parsed, so it understated three lenses; corrected counts over the six cases are solo 6,
`boundaries` 4, `oracle` 4, `state` 5, `recovery` 5, and combined with 1e.1 (2/2/1/1) each lens sits
at **n=6 exactly**. New roots the panel alone found, by lens: `boundaries` `backlog-no-ts`,
`posteriors-last-wins`; `oracle` `off-skip-mark`; `state` `bug-dedupe-ref`, `suite-pins-busy`;
`recovery` `verdict-collapse`, `reconcile-collapse`, `torn-row-skip`, `null-cost-accept`,
`base-tag-unchecked`, `bug-guard-open`. The falsifier is unchanged: no lens is cut. The one
high finding re-run by the parent (`null-cost-accept`: a null `cost_usd` reads as $0, so modelgate
ACCEPTs a candidate with unknown cost) is a live defect in this repo, filed as its own task.

## 1f. A worker that needs a model key runs behind a credential gateway (task #393)

`pi-sandbox` isolates arbitrary code, but a Pi worker is not arbitrary code: it needs the model
API. Copying `~/.pi/agent/auth.json` into the wall would put a long-lived key in the same mount
namespace as every command the worker runs. The credential therefore stays host-side, in the same
place Anthropic's sandbox proxy keeps it: the sandbox agent dir has **no credential**, Pi sends a
placeholder key to an `http://127.0.0.1:3128` baseUrl, the relay carries that to the host proxy,
and the proxy terminates TLS to the real API and adds `Authorization: Bearer <key>` there.

```bash
bin/pi-delegate run --agent worker --sandbox --task "..."
```

- The agent dir is seeded with `settings.json` + `models.json` only; `models.json` redirects the
  provider's `baseUrl` at the relay. `PI_CODING_AGENT_DIR` points there.
- `--upstream HOST[:PORT]` is the only reachable origin; a CONNECT to it is refused (a tunnel
  cannot be given a header), and proxy-form requests may name only that origin.
- Before dispatch, `pi-delegate` runs a **credential probe**: host `auth.json` absent, sandbox
  agent dir starts without one, `PI_SANDBOX_INJECT_TOKEN` absent from `env`, and the API-key
  variable is the placeholder. A failed probe refuses the dispatch; the row records
  `sandbox_probe: held`. Pi materialises an empty `auth.json` (`{}`, 2 bytes) on first credential
  read — it holds no key, and anything larger fails the dispatch as a leak.
- The mounted `--cwd` is rw, so a cwd that contains the agent store (running from `$HOME` or
  `~/.pi/agent` itself) would put the host key back inside the wall. The probe refuses that with
  `check 1: the host auth.json is inside the wall` and tells you to run from a project dir; it does
  not auto-narrow the mount.
- Scope today: static `api_key` providers (OpenRouter); OAuth credentials and local model rails are
  refused with a message rather than silently routed. Extra egress is not granted: the gateway is
  the only host the worker can reach.

Evidence: `tests/pi-sandbox.sh` (header replacement, token absent from env, CONNECT refused) and
`tests/pi-delegate.sh` (a fake TLS model origin receives the injected key while the sandbox store
holds only `{}`, and a cwd holding the agent store is refused by name). A real dispatch completed
on 2026-11-24 at $0.00027/3.2 s, and again on 2026-11-25 from `/tmp/sb393-real` at $0.00031/6.1 s,
both with `sandbox_probe: held` and `sandbox_auth_bytes: 2`.

## 2. Measured thresholds (this host, k=3, selfimprove/runs 2026-11-14)

- **Dispatch floor ≈ 14–50 s wall and ≈ 300–700 output tokens per child.** Six parallel `worker`s
  on 3-line files: 187.5 s vs 19.6 s solo (9.6× wall, 7.9× output tokens) at equal pass.
- **Delegate a subtask when it is worth ≥ ~10× the floor** (≈3–5 min of solo work), or when
  independence is the point, or when the reading would otherwise blow this context.
- **Re-verify the floor** with `pi-delegate flow` after any model or harness change; the number is
  a property of this machine, not of the literature.

## 3. Do not delegate when

- The parent would hold the same context anyway (homogeneous MAS ≈ one agent with KV reuse,
  2601.12307; budget-matched single agent within CI, 2608.23395).
- The task is one file / one symbol (contract + fold exceed the saving).
- The split is by file count over a coupled module (gains come from cohesion, 2606.00953).
- The parent cannot specify the question or check the answer — delegation then degrades accuracy
  (2611.16526). Write the spec or do it yourself.
- The value would be a style role ("architect", "reviewer persona") on the same model — a prompt,
  not a delegation.
- You would nest deliberation: critique loops at every level were up to 3.4× worse at 1.8–2.7× the
  tokens (2605.16205). One level, thin children, judgement in the parent.
- The subtask's success cannot be checked in under a minute. No check → no dispatch.
- The "win" is a retracted paper. Check `comment` for withdrawn/retracted before citing
  (2511.15755: 100% vs 1.7% claim withdrawn after a code audit).

## 4. Work intake — the org mapping

Organizations get delegation right with a backlog, a definition of ready, an owner, WIP limits, an
integration point and a retrospective. This harness has the same artefacts; use them by name.

| Organizational artefact | Harness artefact | Rule |
|---|---|---|
| Backlog / epic | `pi-agenda` tasks and goals | p1 bugs preempt; a new recurring item is a row, not a system |
| Ticket / issue | one dispatch row in `delegation/ledger.jsonl` | id = `run_id` (`task_sha` is only the text hash); never rewritten, superseded by verdict |
| Claim / assignee lock | `bin/pi-claim` + SCOPE field | claim the tree before the first write; one writer per file |
| Definition of Ready | `pi-delegate plan` contract check (6 fields) | <6 fields → not dispatched |
| WIP limit | `MAX_CONCURRENCY=4`, `MAX_PARALLEL_TASKS=8` | count `pi-delegate flow`; don't raise the cap to hide a stall |
| Definition of Done | fold shape + verdict row | "completed" ≠ correct; only a verdict closes the item; the row keeps `reply_tail` |
| Code review | `verifier` on the acceptance command | evidence, not the worker's summary |
| Integration / release | `integrator` after a fan-out | owns hub files, runs the whole-task check |
| Retrospective | `pi-delegate flow` + `pi-delegate report` | weekly; proposals go through `selfimprove/gate.py` |

## 5. Partition rules (pre-dispatch, non-negotiable)

1. **Declare the shards** as file sets and run
   `pi-delegate partition --shard a=... --shard b=...` (add `--strict` for write work).
   Exit 2 = no fan-out.
2. **No file in two shards.** Hub files (`Cargo.toml`, `mod.rs`, `__init__.py`, lockfiles, schemas,
   CI workflows, migrations) belong to exactly one shard, or to the integrator.
3. **Keep a directory whole** when it shares an implicit hub (`mod.rs`, `__init__.py`); a shard is a
   cohesive unit, not a file count.
4. **Order merges along the producer→consumer graph**; a consumer starts only after its producer's
   interface is frozen (2610.07261).
5. **Shard size:** 1–3 files or one cohesive module, and each shard's solo cost ≥10× the floor.
   Six 3-line edits are one solo task, not six children.
6. **Cap:** ≤4 concurrent, ≤8 per fan-out, one level deep. More is a queue, not a swarm.

## 6. Roles and decision rights (RACI-shaped, no role-play)

| Role | Decides | Executes | Checked by | Tools |
|---|---|---|---|---|
| parent | scope, partition, acceptance, accept/reject | integration judgement, final report | own re-read + verifier | all |
| `scout` | nothing (read-only) | search, digest | parent re-reads one ref | read-only |
| `bulker` | nothing (rule is fixed by parent) | applies one rule to N items | count check (`COUNT: rows/items`) | read-only |
| `worker` | nothing (contract is fixed) | scoped edit + acceptance command | `verifier` | read+write in scope |
| `verifier` | pass/fail on evidence | re-runs the check | parent reads the evidence lines | read-only |
| `integrator` | seam fixes only | merge, whole-task check | verifier / parent | read+write, after workers |

Rules: the parent is the only **accountable** role; a child is **responsible** for its item and
**informed** of nothing else. A verifier may veto on evidence, never on taste. No agent gets write
access "just in case" — `tools:` frontmatter is the authorization (2611.08905; 2606.31174 found no
model above 50% workspace-permission precision, so the parent writes SCOPE explicitly).

## 6b. Human-visible work — window lifecycle

A separate terminal chat, a build window or a watch window is a *delegation with a human in the
loop*. It follows the same rules as a subagent: it is opened for a named reason, it is placed so it
can be seen, and it is closed when the work is done.

- **Open** with `bin/pi-term --name <slug> [--cwd DIR] "<task>"`. It launches the terminal, waits
  for the window to map, tiles the desktop (`pi-tile`, the same primitive `pi-shot` uses), focuses
  it, and appends a row to `~/.local/state/pi-win/terms.jsonl`. The title is `pi: <slug>: <task>`,
  so the window is identifiable in `pergola list` and in a screenshot.
- **Use `--exec "<cmd>"`** for a non-chat window (test run, build, log watch). Use `--tmux` for work
  that must survive the window (ssh, long run); it has no tile to place.
- **Cap: two visible `pi-term` windows at once.** More is a queue, not parallelism (Little's law);
  close or hand off before opening a third.
- **Close is the default.** The terminal exits when its command exits; a tmux session dies when the
  command exits. `--keep` is an explicit exception and must be named in the report, with the reason
  the window outlives the task.
- **A window's verdict comes from its task, not its scrollback.** A text-resume window
  (`window:text-N`) has no output a parent can check: `pi-text` calls `pi-delegate reconcile`, which
  writes pass when task #N is done, fail when #N was dropped or a newer window superseded it, and
  leaves an open task's newest window alone (it is not yet decidable). A manual `pi-term` window is
  judged by this protocol (did it deliver? cite the `pi-shot`/`win-log.jsonl` row), and is never
  counted as an unverified dispatch: `pi-delegate backlog` counts dispatches only, because a window
  has no artefact a parent can inspect after it closes.
- **Explicit close** with `pi-term --close <id|title|session>` when the work is done but the chat is
  idle; `pi-term --reap` closes registered targets whose work is gone or older than the 12 h TTL
  (`--ttl`), plus `pi-*` tmux sessions whose pane is no longer pi. The 6 h agenda row `window-reap`
  runs it; `pi-preflight` check `windows` fails on an orphan, so a forgotten window is a red check,
  not a habit.
- **A window is evidence only while it exists and is tiled.** Take the `pi-shot` before closing it;
  after the close, the claim must cite the shot log (`win-log.jsonl`), not the window. The
  tiling/capture rules are `skills/windows/SKILL.md`.
- **No orphan windows across a handoff.** If the task moves to another session, the report names the
  window and whether it stays open; the next session runs `pi-term --list` before opening its own.

## 7. Contract and fold (Definition of Ready / Done)

Six fields, never implied: **GOAL** (one verifiable sentence), **INPUTS** (paths/ids, no "the repo"),
**OUTPUT** (fold shape), **ACCEPTANCE** (command or citation rule), **SCOPE** (files/dirs, read-only
or write), **BUDGET** (turns/minutes; stop and report blocked). Copy-paste templates:
`delegation/contracts.md`.

Fold shapes: `STATUS/CHANGED/EVIDENCE/RISKS` (worker), `VERDICT/CHECKED/EVIDENCE/FIX` (verifier),
`ANSWER/REFS/GAPS` (scout), rows + `COUNT: n/N` (bulker), `STATUS/MERGED/CHECK/RISKS` (integrator).
≤60 lines; refs (`path:line`) not copies; no transcripts. Output tokens cost 30–1000× input
(2605.27787); memory injection grows linearly with depth and is 27.6% of cost at depth 6
(2609.23790).

## 8. Escalation ladder (cheapest instrument that can answer)

`shell` → `laya`/`local-batch` (typed decisions, offline) → `bulker` → `worker` → parent →
`verifier` (different family) → human. Escalate when: two attempts fail the same check; confidence
is below the threshold that matters; the partition gate fails twice; the claim will be reported; or
the work needs a decision the parent cannot make from the evidence. Do not escalate to a bigger
model to compensate for a missing acceptance check (2411.07464: cheap base + selective escalation
cut cost 94.2% while raising success).

## 9. Learn — the loop (PDSA)

1. Every dispatch appends a ledger row (extension and `pi-delegate run` alike).
2. The parent records the real outcome: `pi-delegate verdict pass|fail --run ... --note ...`
   (`--sha` still works: it judges the newest run of that text that has no verdict).
   A text-resume window (`window:text-N`) is judged from task #N's own fate by
   `pi-delegate reconcile`, not by a parent reading a terminal; a manual window is judged by §6b.
   `pi-delegate backlog` reports the rows nobody judged without mutating the ledger, counts
   dispatches as actionable and windows separately, and the weekly `delegation-backlog` row runs
   it and opens one task while an actionable dispatch is open. `expire` is a manual decision
   that erases the evidence and needs `--force`; an unverified cell is reported as MEASURE, never
   success.
   A dispatch row keeps `reply_tail` (the last 40 lines / 2000 chars of the child's reply, task
   #1065), so a verdict written days later quotes what the child actually said: read it with
   `pi-delegate show --run RUN`, `backlog` marks such rows `[tail]`, and an age-based `expire`
   withholds them instead of erasing a row that can still be judged.
3. Weekly: `pi-delegate flow` (throughput, cycle time, first-pass yield, rework, cost per verified
   pass) and `pi-delegate report` (per agent×bucket posterior, KEEP/DROP/MEASURE), plus
   `report --agreement` when a cue default was promoted (policy §1a).
4. A proposal is a hypothesis: A/B it through `selfimprove/run.py` + `gate.py` (k≥3) before it
   becomes a rule here.
5. A recipe that keeps passing is **promoted to code** (script/skill), not re-delegated
   (2603.18000: executable accumulation beats textual experience).
6. Every closed cycle writes `mem pdsa` (Plan/Do/Study/Act) and, if durable, a `mem add`.

Cadence: `delegation-retro` on the agenda (weekly); the `flow` JSON is the Study artefact.
`delegation-backlog` (weekly, exec) reports the unverified rows between retros and files one
task while the count is non-zero.

## 10. Changelog

- **v4.8 (2026-12-19, task #982)** — a run, not a task hash, is judged. Two dispatch rows for sha
  `802848469d16` (and four for `6512b2dad0af`) shared one verdict each, so `backlog` reported 0
  while both runs counted as verified. Every dispatch now carries `run_id`; a verdict names the run
  (`--run`), and `--sha` advances to the newest run of that text without a verdict instead of
  re-judging the same row. Legacy rows keep the v4.7 join. The extension also stores the whole task
  (it cut at 200 chars), so a panel criterion quoted from an ACCEPTANCE clause is no longer
  recorded `criterion_unchecked`. Guard: `tests/pi-delegate.sh` pins two runs of one sha, the
  legacy duplicate, and a criterion past char 200.
- **v4.7 (2026-12-06, `delegation-retro`)** — one verdict judges one row. Study artefact
  `delegation/retro-2026-12-06.json` (`pi-delegate flow --days 30`): 181 dispatches, 125 verified
  (113 pass / 12 fail), 56 expired, first-pass yield 0.904, rework 0.096, wall median 37.8 s
  p90 123.9 s, $6.835, **$0.0547 per verified pass** (10,666 out-tok). Windows 68: 50 verified
  (5 pass / 45 fail), 18 expired, window yield 0.10.

  **v4.5's falsifier resolved, in its own terms:** `verifier/verify` now reads 13 rows, 3 judged
  passes, 0 fails, 10 expired, **mean 0.80** — at the ≥0.8 branch, so the 2026-11-29 MEASURE line
  was a reporting gap, not an independence cue served badly. Coverage is still 3/13 (23%), so the
  cell stays a MEASURE; it is not promoted on three rows.

  **Instrument defect found and fixed the same turn:** `task_sha` hashes the task *text*, so the
  four dispatches of the "Is 2+2 four?" probe shared one sha and a single `fail` verdict joined all
  four rows — `report` read `bulker/other` as 4 verified failures (mean 0.17) and emitted its only
  DROP from a probe. `posteriors` now lets a verdict claim one dispatch row, the newest of its sha
  with `ts <= verdict ts`; the older duplicates stay unverified. Re-measured after the fix:
  `bulker/other` 4 rows, 1 fail, 3 unverified, mean 0.33, and its proposal is MEASURE, not DROP.
  Pinned in `tests/pi-delegate.sh` ("one verdict is counted once, not once per duplicate row").

  `verifier-spec` is **0/14**: no historical verifier pass quotes its acceptance line. The gate
  that refuses such a pass is in the tree and pinned (task #265's criterion check), so this is a
  pre-gate population, not a live hole — the next retro's number is what tests the gate.

  **Not promoted:** the 19 KEEPs the posteriors support restate §1a's existing defaults, and the
  only DROP the report had was the probe artefact above; no cue-table change this cycle (v4's gate
  limit stands). Falsifier for this entry: the next retro shows `verifier-spec` with at least one
  quoted criterion among post-gate verifier passes, and `bulker/other`'s fail column equal to its
  verdict count rather than its row count.
- **v4.8 (2026-12-23, task #1022)** — panel completed to n=6 per lens (7 dispatches, 21 findings, all real, `delegation/panel-yield-2026-12-23.json`); §1e.2's corrected n column and the new roots are recorded there. The falsifier still does not fire. One finding re-run by the parent (`null-cost-accept`) is filed as a live bug.
- **v4.7 (2026-12-17, task #733)** — the §1e.1 falsifier run on the next 6 fix commits (§1e.2):
  no lens reached 0 unique roots or 2 false positives over its cases, so nothing is cut, and the
  v4.6 cut of `boundaries`/`recovery` does not survive fresh cases (each found a root no other role
  did). Combined n per lens is 4–5, not 6 — the missing pairs are filed, not assumed. Harness fix:
  `--plan` for every tester dispatch (12 folds were silently empty, INC-65 class).
- **v4.6 (2026-12-04, task #111)** — tester-lens yield measured on 3 real changes (§1e.1):
  keep `oracle` ($0.0169/unique root, 0 false) and `state` (1 unique, n=1), cut `boundaries`
  (0 unique, 1 false) and `recovery` (0 unique, 2 false). Solo found 2 of 3 seeded defects, the
  panel 1 of 3 (nobody found the pergola axis-choice bug), so a blanket panel is not justified at
  1.5x solo's $/root. Harness `bin/pi-panel-yield`, scorer pinned by `tests/pi-panel-yield.sh`.
- **v4.5 (2026-11-29, `delegation-retro`)** — `report` proposes only what can be acted on. Study
  artefact `delegation/retro-2026-11-29.json` (`pi-delegate flow --days 30`): 127 dispatches, 70
  verified, 56 expired, first-pass yield 0.957, rework 0.043, wall p90 134 s, $5.56, **$0.0794 per
  verified pass** (13,565 out-tok). Two instrument defects the numbers exposed, both fixed the same
  turn: (a) 3 of the 15 proposals were `DROP window:text-N` — a cell nobody chooses to delegate, so
  the advice could never be taken, while the real finding stayed unsaid: `window:text-427` carried
  39 judged windows for one task, 38 superseded, i.e. **one stuck text task was 31% of the month's
  ledger rows**. The class is already guarded (`pi-text` `RESUME_MAX_PER_DAY = 3`), so it is history,
  not a live defect; `report` now names the stuck task and proposes nothing for `window:` agents.
  (b) A cell that was *expired* produced no proposal at all, so `verifier/verify` sat at **10/10
  expired, zero judged rows** — the cue the policy leans on for "a claim authored by the judge" had
  no evidence and said so nowhere. `report` now emits one `MEASURE` line naming every cell that is
  >50% expired: 8 cells, worst `verifier/verify` 10/10, `verifier/patch` 4/4, `scout/patch` 4/4.
  Proposals 15 → 15 lines that are all takeable (14 agent/bucket + 1 coverage).

  **Not promoted, stated plainly:** the eight KEEPs the posteriors support (`worker/patch` 20/20 at
  ~1,994 out-tok, `tester/breaking` 6/6, `tester/verify` 4/4, `debator/understand` 6/6, …) are the
  same cells §1a already defaults to; one `DROP verifier/other` rests on 2 failures and an
  uncategorised bucket, so it stays a proposal, not a rule. No cue-table change this cycle — v4's
  gate result stands (the suite scores coding output; a cue table names agents), and a 1-day-old
  policy does not need a fourth rewrite. Falsifier for this entry: if the next retro shows a judged
  `verifier/verify` cell whose mean is ≥0.8, the MEASURE line was only ever a reporting gap; if it
  shows <0.5, the §1 independence cue is being served by an agent that fails re-verification.
- **v4.4 (2026-11-28, task #484)** — the window verdict path. Measured: 58 of the 65 window rows
  in the ledger were `window:text-<id>` (39 of them #427 alone), only the retry guard judged any,
  and the newest window per task sat in a backlog no session could honestly close. Decision: a
  text window is judged by its task's outcome — `pi-delegate reconcile` writes pass when #N is
  done, fail when #N was dropped or a newer window superseded it, and leaves an open task's
  newest window alone; `pi-text` calls it when a reply closes the task and on the 10-min inbox
  tick. Manual `pi-term` windows stay under §6b and are excluded from the backlog count:
  `pi-delegate backlog` reports `N unverified dispatches` plus a separate window line, and files
  a task only when an actionable dispatch is open. Pins: `tests/pi-delegate.sh` (reconcile, and
  a window alone opens no task), `tests/pi-text.sh` ("closing the task judges its window").

- **v4.3 (2026-11-28, task #501)** — three cue-table defects, all measured on the same held-out set:
  agreement **18/20 → 19/20**, `h10` unchanged and still policy-consistent (§v4.2 below).
  (1) **`bug` as a category label is not a break-it lens.** `bugs?` was a bare alternative in
  `breaking`, so “Triage all 1,200 open issues into **bug**/docs/feature” matched the lens and
  `tester` outranks `bulker` on the ordering list; the word now counts only as the object of a verb
  (`find|hunt|look for|locate|reproduce|file|report … bugs?`), with a preposition
  (`bugs? in|with|on`) or as `buggy`. `Fix the bug in login` still routes `worker` (patch+breaking,
  worker first), `Triage the bug backlog` now routes `bulker`.
  (2) **`shell_first` ate the break-it lens.** `find` is a shell cue, so “Find bugs in the new
  parser” lost `breaking` and went SOLO — no single `rg` produces failures. The rule (now one
  helper, used by `decide` and `plan` instead of two copies) does not fire when `understand` or
  `breaking` is present.
  (3) **`vulnerab` never matched a real word.** With a hard closing `\b` it matched the bare stem
  only, so “vulnerability” — the only spelling that occurs — matched nothing; it is `vulnerab\w*`.
  Also: a comma-grouped count (`1,200`, `4,000`) is a population and now cues `bulk`, which is what
  made “Sort 4,000 pull requests into bug/chore/feature” reach `bulker`.
  Recorded run: `delegation/agent-choice-heldout-result-v4.3.json` (the pre-fix 18/20 stays at
  `agent-choice-heldout-result.json`; the labels themselves were not edited). Pinned in
  `tests/pi-delegate.sh` with five cases, including the two label shapes the fix must *not* break.
- **v4.2 (2026-11-25, tasks #395/#481)** — the falsifier, and the narrow rule's lower bound. The
  held-out agent-choice set (20 texts, labels frozen at sha256 `7ba2df2a…` before any run;
  `delegation/agent-choice-eval.py`) scores the cue table at **18/20 (90%)**. `h10` is the known
  shell-first/recon tension — `rg` answers “find where X is defined”, so SOLO is policy-consistent
  and the looser label was mine. `h13` is a real miss: “Triage all 1,200 open issues into
  bug/docs/feature” routes `tester` because the category word “bug” matches `breaking` and tester
  outranks bulker — filed as bug #501 rather than tuned away on the held-out set. Also fixed:
  `narrow` was `len(files) <= 2`, so a patch naming *no* file counted as one of “one or two named
  artefacts” and went SOLO; it is now `1 <= len(files) <= 2`, pinned in `tests/pi-delegate.sh`.
- **v4.1 (2026-11-24, task #396)** — the backlog nobody reported. One bulk `expire` on
  2026-11-20 erased 35 unverified rows and no agenda row ran the command, so the next 14
  dispatches and 42 window rows sat unjudged. `pi-delegate backlog` now reports them without
  mutating the ledger, the weekly `delegation-backlog` row runs it and opens one deduped task
  while N>0, and `expire` is a dry run unless `--force` (expiring is a judgement, not a
  schedule). `pi-preflight delegation` also failed on every run since v4 landed because it
  pinned the literal "v3" in the header; it now reads the version marker.
- **v4 (2026-11-24, task #395)** — measured agent defaults (§1a). Three cells have ≥3 verified
  samples with no failure and are now the defaults the decider implements: `worker/patch`
  **20/20** (21 dispatches, ~1,994 out-tok), `tester/breaking` **4/4** (8 dispatches),
  `tester/verify` **3/3** (7 dispatches). One real gap was found and fixed: `falsify` and
  `prove … wrong` matched no cue, so two dispatches a tester had verified were routed SOLO or to
  `verifier`; the `breaking` cue now carries that vocabulary, and the two flips are the whole
  change (agreement 10/44 → 12/44 verified dispatches, zero regressions). `pi-delegate report
  --agreement` is the new, re-runnable consistency metric; it is descriptive, the posterior still
  decides KEEP/DROP.

  **What the gate measured, stated plainly.** `selfimprove/run.py` + `gate.py` at k≥3 is the loop's
  instrument for harness *prose*, and it does not accept this promotion, so v4 is not a gate
  ACCEPT. Reason measured, not assumed: the suite's delegation tasks are saturated at base —
  `log-fanout`/`parallel-fix` 3/3 each (deleg arms 2026-11-14), `semantic-shards` 2/3 and
  `upgrade-brief` 2/3 where the single miss is run noise (2610.04433), and the hardest deterministic
  class scored base 4/4 (cycle 18) — so a cue-table arm cannot win the ≥2 tasks the gate requires
  without a task regressing. A cue table names agents; the suite scores coding output. Honest
  limit: the three cells are verified dispatches, not a comparison of agents on the same task — the
  evidence says these agents *succeeded* at these cues, not that they beat the alternative there.
  Falsifier: a held-out agent-choice set (≈20 fresh cue texts with labels written before the run)
  scored against the cue table, the way `delegation/route-eval.py` scores the 7-way route. Filed as
  a task, not claimed here.
- **v1 (2026-11-14)** — initial policy from the paper sweep; 4 agents; ledger + posteriors +
  verdicts; A/B flag `run.py --subagent`.
- **v2 (2026-11-14)** — two falsified hypotheses: recon delegation lost to the shell; six parallel
  3-line workers were 9.6× slower. Added shell-first, the ≥10× floor, and the ≥3-verified-samples
  rule.
- **v3.7 (2026-12-02)** — an agreement gate is not a correctness check (#720): the local rail's
  ledger row said `status: completed`, `answered=1/1`, `gate=shuffle-2` for an answer that was wrong
  ("Is 2+2 four?" → "no"), so a residue-free path existed on stability alone. The row now carries
  `gate` (`check|check-failed|check-error|second|shuffle|none`) and `verified`, and `completed` is
  reserved for a checker's verdict; same-family or cross-family agreement is `unverified`, with the
  answer still delivered at $0 and anything factual sent to the cloud rail. `--check PATH`
  (`{id,text,answer}` on stdin, exit 0 = correct) is the only correctness gate; an unrunnable
  checker escalates rather than trusts. Pinned by `tests/local-batch.sh` (stub origin, no model)
  and `tests/pi-delegate.sh`.
- **v3.6 (2026-12-01)** — the local rail is wired, not just refused (#577): pi-rail flips the
  default to `local/*`, and `worker` (no `model:` line) followed that default into the harness —
  the old refusal looked only at `--model`/agent model, so it missed exactly that case and the
  dispatch ran 397 s+ or died on a timeout. Now `run` checks the *effective* model (explicit, agent,
  then `settings.json`), and while the marker `rail/engaged.json` is engaged it runs
  `pi-delegate local`: `bin/local-batch` one fixed rule over JSONL items, default gate
  option-order shuffle (`--choice`, same model — this router is `--models-max 1`, so a
  `--second-model` gate swaps and reloads per item), residue written to
  `delegation/local/<sha>/escalate.jsonl` for the cloud rail, cost 0, one ledger row per dispatch.
  `--no-local` opts out; `--via-local` runs the fallback on an explicit local model request.
  Measured 2026-12-01: 3 labels, 3/3 agreed, 36 s cold on qwen2.5-1.5b + shuffle-2.
- **v3.5 (2026-11-24)** — sandboxed worker (§1f): `pi-delegate run --sandbox` puts the model key in
  the host proxy (`pi-sandbox --upstream/--inject-auth`) instead of `auth.json`; a pre-dispatch
  credential probe refuses a wall that could read the key.
- **v3 (2026-11-15)** — org-shaped protocol: Definition of Ready (6 fields, checked by `plan`),
  partition gate (`partition`, from 2610.07261's 1/9 → 9/9), WIP caps, `integrator` role,
  RACI-shaped decision rights, escalation ladder, flow/economics metrics (`flow`), retraction
  guard. Evidence: 19 verified arXiv ids + org literature; one retracted claim caught and barred.
- **v3.4 (2026-11-16)** — tester panels (§1e): `tester` + `redteam` agents, assigned disjoint
  lenses (boundaries/state/oracle/hostile-input/faults/compat/security/recovery), equal budget,
  no shared findings before the merge, repro-or-hypothesis, test-the-test. `pi-delegate panel`
  emits the dispatch set. Evidence: `research/tester-diversity.md` (5 verified ids, 1 replication).
- **v3.3 (2026-11-15)** — heterogeneous targets (§1d): the roster's four cloud families, plus the
  local rails (laya / local-gen / local-batch) and a measured refusal of Pi subagents on `local/*`
  (397 s for a 2-token reply). Added `pi-delegate targets`, per-model spend in `flow`, and the
  `--allow-local` guard.
- **v3.2 (2026-11-15)** — routing signals measured (§1c): Laya 7-way 25% vs regex 54%, hybrid no
gain; `visible` 88% so it advises the window decision only; added the `window` cue + WINDOW route,
`pi-delegate route` / `route-report` and `delegation/route-eval.py` to accumulate labels for a
future `fit()`.
- **v3.1 (2026-11-15)** — window lifecycle (§6b): `pi-term` now tiles the window after it maps,
  records it, closes on command exit, and reaps orphans/stale targets (`--list`, `--close`,
  `--reap`, `--ttl`); two-window cap; 6 h `window-reap` agenda row; `pi-preflight` check `windows`.
  Rationale: the org rule is “a window you open is a window you place and a window you close”,
  and an untracked window is the visual equivalent of an unverified fold.
