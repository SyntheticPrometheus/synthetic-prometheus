# open swarms: how to use them

status: done
date: 2026-11-23
method: seeds -> hops -> primary sources; every claim carries an id

Decision this flips: whether delegation on this host stays one-owner fan-out (`delegation/policy.md` §1) or gains a peer handoff path. The number that would flip it back: more than 50% of real `pi-swarm` runs ending `stop=cap` or `stop=drift` (measured over the transcript directory, n≥20), or a median turns-to-close of 1 with no fold better than a single dispatch.

## Research

Round 0 — the artifact at source: `openai/swarm` README + `swarm/core.py`, fetched 2026-11-23 with `web_get`.
- `openai/swarm` — two primitives only: an `Agent` (name, instructions, functions, model) and a **handoff**, a tool function that *returns another Agent*; `client.run()` loops completion → tools → maybe switch agent, and the only shared state is the `messages` list, each message carrying a `sender`; `max_turns` defaults to `float("inf")`, so the library has no cap — the "swarm" is a stateless while-loop and every safety property is the caller's. — bears on us: cheap to express over the roster I already have, and the missing cap is the first thing to add.
- `openai/swarm@main` deprecation banner — Swarm is **replaced by the OpenAI Agents SDK** ("production-ready evolution"); take the primitive, not the code. — bears on us: no new pip dependency; `bin/pi-swarm` is bash over `bin/pi-delegate`.

Round 1 — evidence already re-fetched and title-checked in `research/ai-swarm-delegation.md` (2026-11-15, ids verified with `arxiv.py get`, one retraction caught). The five that decide this:
- `2610.07261` — pre-declared disjoint scopes lifted clean integration 1/9 → 9/9 and merge conflicts 13 → 0 (live breaking contract 0 → 1.0) — a handoff target list is the same pre-declaration applied to a conversation instead of a file.
- `2608.25277` — natural-language coordination ate 40–60% of the token budget; a 155-token typed router gained +12.7 pp on τ-retail at 3.2× compression, while graph-only regressed 14.6 pp on AppWorld — a `HANDOFF: verifier` line is a typed edge with a prose escape hatch; keep both.
- `2606.28362` (LUMEN) — multi-agent helped extraction but hurt screening across 11 agents, full review $19–29 — a swarm is per-phase, never a uniform pipeline.
- `2609.23790` — injected-memory cost is linear in depth: 0 at depth 1 → 27.6% at depth 6 (R²=0.9974) — bound the transcript each hop sees (pi-swarm tails 6 rows, 400 chars each).
- `2609.32635` (TrustFork) — orchestrators acted on a risky subagent answer despite contradicting evidence in 72.0% of cases — authority stays with reproduced evidence; `stop=closed` is a claim and the parent re-runs the check.

Round 2 — recursion and doubling. Parent question of "should agents hand off to each other": *who owns the artifact when nobody owns the conversation?* One hop out: the drift case, where unconstrained agent-to-agent dialogue bypasses the designated framework (Wikipedia, "Multi-agent system": protocol drift) — exactly what the roster check and the cap make loud.

## Tangential (2x)

- tangential: openai-agents-sdk-migration — from open-swarms-how-to-use-them — the SDK ships sessions + handoffs + guardrails with maintained semantics; if it exposes a bounded handoff, the ~130-line `bin/pi-swarm` is redundant and should be deleted (remove-first), but it drags a hosted session store and a Python dep onto a host that needs neither.
- tangential: agent-card-retrieval-at-scale (`2610.21113`) — from open-swarms-how-to-use-them — 98.8% input-token cut and 70.9% latency cut at 1,000 agents; irrelevant at a 4-agent roster, and the trigger to replace the hardcoded roster string is a roster >20, not now.

## Systems impact

- `bin/pi-swarm` — create — evidence `openai/swarm core.py` — 130-line bounded handoff loop: one dispatch per turn, declared targets, hard cap, JSONL transcript.
- `tests/pi-swarm.sh` — create — evidence `2606.27416` (rules in code that fails loudly) — 9 pins: chain closes, transcript shape, drift exits 2, cap exits 2, one-shot, byte-identical repeat, roster bound, decorated handoff, runner failure exits 1.
- `delegation/policy.md` §1b — change — evidence `2610.07261` + `2609.32635` — states when handoff is allowed (declared roster, read-only turns, cap) and that the close is re-checked by the parent.
- `bin/pi-delegate` — change: none — evidence `subagent/ledger` — the swarm calls `run`, so every turn lands in `delegation/ledger.jsonl` and `pi-delegate flow` counts it without a second accounting path.
- a chat bus / shared mutable workspace / agents that create agents — remove: never added — evidence `2609.27900` (delegated harm 30.6% → 77.6% under full execution) and `CONCURRENCY.md`.

## Loops

- loop: swarm-close-rate — metric: share of runs ending `stop=closed` and median turns-to-close, counted from the `--transcript` JSONL over n≥20 runs — falsifier: >50% cap/drift, or median 1 turn with no fold better than a single dispatch — guard: `tests/pi-swarm.sh` via `pi-tool pins`/`pi-preflight tools` — probe: none — the cap and drift exits are already pinned as tests (cases 4 and 7), so a separate probe duplicates them — cadence: none until 20 real runs exist, then a monthly `swarm-eval` row with a written command.

## Debate

- FOR: `2610.07261` (pre-declared scopes 1/9 → 9/9 clean) and `2608.25277` (+12.7 pp with a typed edge at 3.2× compression) say declared edges beat free prose; handoff is the cheap way to say "this slice belongs to a different reader", and `2606.28362` says uniform pipelines lose, which argues for a per-task next agent.
- AGAINST: `2611.16526` — delegation gave no consistent accuracy gain and degraded when the orchestrator could not specify the route; `2609.23790` — every extra hop adds injected-memory cost linear in depth; `2609.32635` — the orchestrator follows the last plausible answer 72% of the time, so a peer conversation can launder an unverified claim into the close.
- decision: keep — because the FOR number (9/9 vs 1/9) is a pre-declaration effect that roster membership reproduces at zero extra machinery, and the AGAINST numbers are what the cap (turn 4) and the roster check price in; the reversal trigger is measured, not argued.

## Test

- red: `bin/pi-swarm --help` did not exist (exit 127) — the host had no way to express a handoff except re-dispatching from the parent, so a 3-agent chain cost 3 parent turns and grew the parent's context by the whole transcript.
- green: `tests/pi-swarm.sh` → 9/9 ok; `bin/pi-tool check pi-swarm` → ok (ran twice, byte-identical); `bin/pi-tool lint pi-swarm` → 0 errors; a real dispatch (`--roster integrator`, default runner) → `swarm cc9c3b811c0c turns=1 stop=closed`.
- tester: `tester` — technique: fault|boundary — broke it five ways: decorated `HANDOFF: **verifier**` closed silently (test 8); a flag with no value hung forever (test 10); an empty rc-0 reply recorded `stop=closed` (test 11); `scout, Worker` rosters never matched (test 12); `--max-turns 0` claimed a cap that never ran (test 13) — all five fixed in `bin/pi-swarm` and pinned.

## Implementation

- path: `bin/pi-swarm` — check: `bin/pi-tool check pi-swarm && tests/pi-swarm.sh` — status: done
- path: `tests/pi-swarm.sh` — check: `tests/pi-swarm.sh` — status: done
- path: `delegation/policy.md` §1b — check: `bin/pi-agenda next` — status: done
