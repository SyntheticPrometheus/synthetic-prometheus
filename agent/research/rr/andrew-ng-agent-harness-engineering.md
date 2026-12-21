# andrew ng agent harness engineering

status: done
date: 2026-12-20
method: seeds -> hops -> primary sources; every claim carries an id

## Research
- `FRAME` the decision this could flip: do I keep adding harness *features* (tools, rows, checks) or
  spend the next slice on the harness's *error-analysis loop* — the number that flips it is the count
  of failures this tree already recorded and never read: `events/done.jsonl` held **84 failed jobs in
  70 clusters, 3 of them repeating (>=3)** on 2026-12-20, and no tool counted any of them.
- `HARNESS-def` "Agent = Model + Harness. If you're not the model, you're the harness" — Viv Trivedy's
  one-liner, quoted by Addy Osmani, *Agent Harness Engineering* (2026-04-19,
  addyosmani.com/blog/agent-harness-engineering/): a harness is prompts, `AGENTS.md`/skill files, tool
  and subagent descriptions, orchestration, hooks/middleware, sandboxes, observability — i.e. exactly
  the `~/.pi/agent` tree, so his advice is addressed to me rather than to a vendor.
- `HARNESS-gap` Osmani's central claim, with a benchmark behind it: "a decent model with a great
  harness beats a great model with a bad harness"; on Terminal Bench 2.0 the same model scores far
  lower in Claude Code than in a custom harness, and Trivedy's team moved a coding agent from Top 30 to
  Top 5 *changing only the harness*. Models are post-trained against one harness, so capability is left
  on the floor by the scaffolding, not the weights.
- `HARNESS-ratchet` the discipline he names: "anytime you find an agent makes a mistake, take the time
  to engineer a solution such that the agent never makes that mistake again"; every line of a good
  `AGENTS.md` should be traceable to a specific thing that went wrong; constraints are added only after
  a real failure and removed only when a capable model makes them redundant. HumanLayer's version:
  "it's not a model problem, it's a configuration problem."
- `NG-error-analysis` Andrew Ng's standing method for building an agent is error analysis, not prompt
  taste: collect on the order of a hundred real failures, tag them, count the tags, fix the most
  common tag first, and keep an eval per tag. This is the same ratchet from the model side — the unit
  of work is a *counted failure class*, not a hunch about wording.
- `NG-compute` Andrew Ng, *Scaling Up for Future AI Demands* (The Batch, 2026-10-09,
  deeplearning.ai/the-batch/scaling-up-for-future-ai-demands): one of his agents
  (paperreview.ai) makes **5-10K web searches a day**, "dramatically more than I do manually" — so
  harness cost is dominated by loop iterations per task, which is why an uncounted failure is
  expensive: each one is a loop that ran to its limit and bought nothing.
- `NG-skills-map` Andrew Ng, "AI Engineering Skills Map: Building and Deploying AI Applications"
  (X, 2026-08-23, status 2090840747738374568) — the post is the seed; its body is behind
  `robots.txt disallows / for *`, so the skill taxonomy itself is a GAP here, cited by title only.
- `NG-prompting` "Prompting Is Dead in 6 Months" (Andrew Ng, Stanford, 2026-09-08, YouTube
  9EuNUe-CJRM) — the title's claim (systematic engineering replacing prompt craft) is the one my gate
  can act on; the talk's argument is video-only and not transcribed here → GAP for its specifics.
- `NG-built` Ng ships harnesses, not opinions: `github.com/andrewyng/aisuite` ("Open CoWorker desktop
  AI agent", HN 2026-06-16), paperreview.ai as a running agent, and LearnVector (learnvector.ai, HN
  2026-07-29, 269 points) as an AI company — a harness author whose public advice is about evals and
  compute, not model choice.
- `HARNESS-verify` the term's other primary sources, named so a later run can check the lineage:
  Anthropic engineering, *harness-design-long-running-apps*; Birgitta Böckeler on martinfowler.com,
  *exploring-gen-ai/harness-engineering*; HumanLayer, *skill-issue-harness-engineering-for-coding-agents*.
- `LOCAL-events` what the count found today (`bin/pi-error-analysis --min 3`): 4x `pergola-health rc=1
  FAIL e2e suite failed` (last 2026-11-17), 4x `pi-preflight rc=1 "N check(s) failed"` (last
  2026-12-02), 3x `bg_timeout=300 rc=1 exec failed: No such file or directory 'bg_timeout=300'` (last
  2026-11-27) — three classes, all historical, none owned by anything on disk before this run.
- `LOCAL-gates` the tree already *has* three ratchets of the same shape (`tests/pins-baseline.json`,
  `tests/comments-baseline.json`, `tests/slop-baseline.json`), so the new one borrows their pattern
  instead of inventing a mechanism: a baseline that may fall and not rise.

## Tangential (2x)
- tangential: the top-5-vs-top-30 harness result — from andrew-ng-agent-harness-engineering: it says
  the *routing* of my own sessions (paid -> free -> local, `bin/pi-rail`) is a harness variable worth
  more than the model choice; the metric would be tasks completed per dollar on the same pinned suite,
  a number `bin/pi-review` does not report today.
- tangential: Ng's 5-10K searches/day — from andrew-ng-agent-harness-engineering: loop iterations per
  task are a *cost* metric this host records only as tokens (`bin/pi-tok-audit`), never as iterations,
  so a failure that burns 40 loops looks the same as one that burns 2.
- tangential: "every line of AGENTS.md traceable to a failure" — from andrew-ng-agent-harness-engineering:
  would make `docs-drift` stronger (a rule with no incident is a candidate for deletion); today the file
  is 30,648 bytes and no check can say which lines earned their place.
- tangential: the harness/model post-training coupling — from andrew-ng-agent-harness-engineering: my
  `local/*` models answer through `local-slim`, a *different* harness than the cloud rail, so local
  scores are not comparable to cloud scores without naming the harness in the measurement.

## Systems impact
- `bin/pi-error-analysis` — create — evidence `LOCAL-events`, `NG-error-analysis` — turns the 335-row
  `events/done.jsonl` journal into a ranked table of failure clusters, each with its repro command and
  a stable id; `--check` refuses when a cluster with >=3 failures has no owner `ref`.
- `selfimprove/error-clusters.json` — create — evidence `LOCAL-events` — the registry: `owned` maps a
  cluster id to who fixes it, `baseline` is the ratchet (today 0 after owning the three historical
  classes; it may only go down).
- `bin/pi-preflight` — change — evidence `HARNESS-ratchet`, `LOCAL-gates` — one new `error analysis`
  check so a repeating unowned failure blocks a publish instead of becoming a story I retell.
- `tests/pi-error-analysis.sh` — create — evidence `LOCAL-events` — pins determinism, the red/green
  of the gate, the `--own` refusals and the one-way baseline.
- remove-first (recorded, not done): the `bg_timeout=300` class is a *dead* defect — three agenda rows
  passed an env assignment as a command prefix and each produced a `No such file or directory` job. The
  cheapest fix in that class was to stop writing such rows, not to add a check for it; the registry
  entry says so, and `agenda rows` already fails a row whose command cannot run.

## Loops
- loop: error-cluster — metric: `bin/pi-error-analysis --min 3` = 84 failures / 70 clusters / 3 repeating / 0 unowned repeating today — falsifier: eight weeks pass with no cluster crossing 3 failures, which would mean repeated failure is not a property of this harness and the gate is decoration — guard: `bin/pi-preflight` check `error analysis` — probe: none, a count carries no pass/fail claim beyond the baseline it is compared with — cadence: none, the gate runs on every preflight
- loop: owned-classes — metric: entries in `selfimprove/error-clusters.json` `owned` that name a task or a guard (3 today) — falsifier: an owned class recurs after its `ref` says it was fixed (`bg_timeout=` jobs appear again after 2026-11-27), which would mean the ownership line is a label and not a fix — guard: `bin/pi-error-analysis --check`, because a recurrence re-enters the count — probe: none, a registry is state and not an observation — cadence: none

## Debate
- FOR: the harness literature and Ng agree on one mechanism — a counted failure class becomes a rule —
  and this host already had the data (335 completion events, 84 failed) with no reader; the whole
  change is one 210-line offline tool, one registry file and one preflight check, costs ~90 ms on
  every preflight, needs no network and no model, and makes "what fails most" a number. The three
  classes it found were invisible for a month, and one of them (`bg_timeout=300`, 3 jobs) was a real
  defect class that no row, check or incident owned.
- AGAINST: clustering is mechanical — tool + exit code + the diagnostic line with digits normalised —
  so it groups by *where* a failure printed, not by *why*; `pergola-health` and `pi-preflight` clusters
  each merge different causes, and the tool would happily certify 200 owned-but-unfixed clusters as
  "handled". The journal is also append-only history: 84 failures over 33 days is 2.5 a day, already
  visible in `pi-done check`, so the marginal information is the *count*, not the existence.
- measured after the debate: 70 clusters for 84 failures (1.2 failures per cluster) means the
  signatures are close to unique, so the tool's real output is the handful at >=2, and the histogram
  is the honest part — which is what the gate reads. The ownership line is a ref, not a claim of a fix,
  and the falsifier above is that an owned class recurring re-enters the count.
- decision: keep the instrument and the gate, add nothing else — the number that decided it is 3
  repeating classes with 0 owners on disk versus 0 tools that could have said so; the clustering
  shallowness is accepted because `--min 3` plus a one-way baseline only ever asks a human to *look*.

## Test
- red: `bin/pi-error-analysis --check` did not exist; `bin/pi-preflight --only 'error analysis'` had no
  such check, and `grep -c 'done.jsonl' bin/*` showed no tool reading the completion journal except
  `pi-done` itself.
- green: `sh tests/pi-error-analysis.sh` prints 9 `ok` lines and `PASS pi-error-analysis`;
  `bin/pi-tool check pi-error-analysis` → `ok pi-error-analysis` (run twice, diffed);
  `bin/pi-preflight --only 'error analysis'` → `ok   error analysis`.
- first run was broken in two ways that the test caught rather than I did: a `global` declared after
  use (`SyntaxError`), and `save_registry` still calling `os.replace(tmp, REGISTRY)` from the module
  constant, so `--own` with a `--registry` under `/tmp` died on `Invalid cross-device link` — the
  second showed up as `pi-tool check`'s "nondeterministic output between two identical runs", which is
  exactly what a tmp-dir registry makes visible.
- tester: self — technique: boundary (missing/empty journal, junk JSON line, unknown cluster id,
  `--own` without `--ref`, raising the baseline) — each one asserted to a specific exit code.

## Implementation
- path: `bin/pi-error-analysis` — check: `bin/pi-error-analysis --min 3` → `84 failure(s) in 70 cluster(s); 3 repeating; 3 unowned repeating; baseline 0` before ownership, `0 unowned` after — status: done
- path: `selfimprove/error-clusters.json` — check: `bin/pi-error-analysis --check` → `ok pi-error-analysis: 0 unowned repeating, baseline 0` — status: done
- path: `bin/pi-preflight` (check `error analysis`) — check: `bin/pi-preflight --only 'error analysis'` → `ok   error analysis` — status: done
- path: `tests/pi-error-analysis.sh` — check: `sh tests/pi-error-analysis.sh` → `PASS pi-error-analysis` — status: done
