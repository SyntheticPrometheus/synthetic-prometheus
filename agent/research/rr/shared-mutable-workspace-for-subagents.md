# shared mutable workspace for subagents

status: done
date: 2026-11-23
method: seeds -> hops -> primary sources; every claim carries an id

Decision this flips: whether parallel subagents on one task may share writable state at all (the
swarm digest removed it: "shared mutable workspace — remove: never added"), or whether the only
artifact path stays child -> parent context. The number that would flip it back: a run of
`pi-workspace check` finding tampering or a lost write in ≥1 of 10 real workspaces, or the parent's
context growing by more than the saved round-trip (measured as prompt tokens in `delegation/ledger.jsonl`).

## Research

- `blackboard-hearsay-1980` — Hearsay-II (Erman, Hayes-Roth, Lesser, Reddy, 1980) coordinated
  independent knowledge sources through one shared, mutable *blackboard* of partial hypotheses,
  with opportunistic control instead of a fixed call chain — the shared workspace is a 45-year-old
  coordination primitive, not a new risk: what it needs is a scheduler, which here is the supervisor.
- `2610.07261` — pre-declared disjoint scopes lifted clean integration 1/9 -> 9/9 and cut merge
  conflicts 13 -> 0 — a lease per path is that pre-declaration, enforced at write time instead of
  discovered at integration.
- `2609.27900` — delegated harm rose 30.6% -> 77.6% under full execution rights — the failure is
  *execution*, not *storage*: so the workspace has no verb that runs an agent-supplied command, and
  the roster is named by the supervisor, not by the caller.
- `2606.31174` — ClawArena-Team, 41 scenarios: privilege granting, not model quality, was the
  management bottleneck — the cheap lever is a narrow grant (put/lease/note) rather than a wider
  one (shell, network, git).
- `2609.23790` — injected-memory cost is linear in depth (0 at depth 1 -> 27.6% at depth 6,
  R²=0.9974) — a file on disk is a pointer, not an injection: the parent folds a path plus a sha,
  and the transcript no longer carries the artifact.
- `2606.27416` — verifier-driven research with up to 12 parallel coding agents — parallelism at
  that width needs somewhere for 12 writers to land, and `pi-claim` already proves the lease model
  at session granularity (`CONCURRENCY.md`, measured 2026-11-15).

Round 2, parent question: *who owns the artifact when the writer is a subagent with no session?*
One hop out: `pi-claim` leases are keyed by session id, so a subagent inherits its parent's lease —
at agent granularity the lease has to be its own record, which is why the claim, the writer and the
sha live in the workspace manifest rather than in `claims/`.

## Tangential (2x)

- tangential: crdt-vs-lease-for-agent-artifacts — from shared-mutable-workspace-for-subagents — if
  conflict-free replicated data types make last-writer-wins safe for text, the lease becomes an
  optimisation rather than the safety property and half this tool can be deleted; measured trigger
  is a lost write in the concurrency pin, which is currently 0/24.
- tangential: agent-sandbox-shared-fs — from shared-mutable-workspace-for-subagents — `bin/pi-sandbox`
  already isolates a child's filesystem; if a sandbox could mount one read-write directory per agent,
  the lease would be kernel-enforced and `pi-workspace check` would only have to audit, not police.

## Systems impact

- `bin/pi-workspace` — create — evidence `2606.31174` — 460-line supervised workspace: named roster,
  lease per path, sha256+rev per write, append-only notes, `check` re-reads the disk, `close` seals only a clean tree.
- `bin/pi-swarm` — change: none — evidence `blackboard-hearsay-1980` — handoff stays transcript-only;
  a swarm turn that needs to hand over an artifact now names a workspace path instead of pasting it.
- `delegation/policy.md` §1b.1 — change — evidence `2610.07261` — states when a shared workspace is
  allowed (supervisor-named roster, lease per path, no execution verb, clean check before close).
- `bin/pi-claim` — change: none — evidence `CONCURRENCY.md` — session leases and agent leases stay
  separate registries on purpose: a subagent must not be able to release its parent's tree.
- `workspace/` — create (state, git-ignored) — evidence `2609.23790` — artifacts and manifests live
  outside the repo so a workspace is never committed or published by accident.

## Loops

- loop: workspace-integrity — metric: `bin/pi-workspace check` findings per real workspace and the count of concurrent puts lost, both from `events.jsonl` — falsifier: any `tampered:`, `orphan:` or `unknown-agent:` line in a real run, or a lost write in `tests/pi-workspace.sh` case 8 — guard: `tests/pi-workspace.sh` (12 pins) run by `pi-tool check pi-workspace` and `pi-preflight tools` — probe: none — the tamper case and the 24-writer race are pinned as tests 5 and 8, so a separate probe would run the same assertions against the same tool — cadence: none until 10 real workspaces exist, then a monthly `workspace-audit` row running `pi-workspace list` plus `check` on each open workspace

## Debate

- FOR: `blackboard-hearsay-1980` says shared mutable state is how independent solvers coordinate at
  all; `2610.07261` prices the missing discipline (1/9 -> 9/9) and the lease is that discipline moved
  from integration time to write time; `2609.23790` says a path+sha fold costs ~0 tokens against a
  whole artifact in the parent's context.
- AGAINST: `2609.27900` (30.6% -> 77.6% under full execution) says giving agents write access is how
  delegation becomes harm; `2606.31174` says the bottleneck is the grant itself, and every new
  writable surface is a grant a supervisor must now audit; a workspace is also a place for two agents
  to quietly disagree with no transcript showing it.
- decision: keep — because both AGAINST numbers measure *execution rights* and *grant width*, and
  this tool has no execution verb and a roster the supervisor fixes before any agent runs (exit 3
  otherwise); the reversal trigger is a tamper or lost write in a real workspace, counted, not argued.

## Test

- red: before `bin/pi-workspace`, two subagents had no way to hand over a file except through the
  parent's context (`bin/pi-swarm` holds a transcript, not a tree), and a repo path is guarded by
  session leases that a subagent shares with its parent — so the first writer would win silently and
  the second would clobber it with no record.
- green: `tests/pi-workspace.sh` -> 12/12 ok, including 24 concurrent puts of distinct paths with 0
  lost and 12 racers on one path with `rev == wins`, one file and one lease; `bin/pi-tool check
  pi-workspace` -> ok (run twice, byte-identical); `bin/pi-tool lint pi-workspace tests/pi-workspace.sh`
  -> 0 errors, 0 warnings.
- tester: `tester` — technique: state|boundary — attempted: a write outside `put` (caught as
  `tampered:`), `close` over a dirty tree (refused), a write after close (exit 4), `../escape.md`
  (refused, exit 2), an empty note (refused), a stale lease stolen silently (it is reported by
  `check` and needs `--takeover`, which records the takeover event) — the first two were real
  findings and are pinned as tests 5-7.

## Implementation

- path: `bin/pi-workspace` — check: `bin/pi-tool check pi-workspace && bin/pi-tool lint pi-workspace` — status: done
- path: `tests/pi-workspace.sh` — check: `sh tests/pi-workspace.sh` — status: done
- path: `delegation/policy.md` §1b.1 — check: `bin/pi-preflight` — status: done
