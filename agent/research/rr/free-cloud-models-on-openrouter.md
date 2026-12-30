# free-cloud-models-on-openrouter

status: done
date: 2026-11-29
method: seeds -> hops -> primary sources; every claim carries an id

## Research
- `or:models-2026-11-29` OpenRouter serves **475** models, of which **10** carry a `:free` suffix
  with `pricing.prompt = pricing.completion = 0` and context 262,144–1,048,576 tokens (baidu/
  ernie-5.5-flash-preview, liquid/lfm-3-1.7b, particle-ai/particle-1, recursive/flint-v1.0,
  nvidia/nemotron-3.5-super-vl, nvidia/nemotron-3.5-lightning, nvidia/nemotron-3-ultra-550b-a55b,
  nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, google/gemma-4-26b-a4b-it, google/gemma-4-31b-it).
  Source: `GET https://openrouter.ai/api/v1/models`, measured on this host.
- `or:free-probe-2026-11-29` **8 of 10** answer a real one-token completion. The two Google models
  return `{"error":"Provider returned error"}` with HTTP 200-shaped bodies: a free listing is not a
  working rail.
- `or:toolcall-2026-11-29` `nvidia/nemotron-3.5-lightning:free` returns
  `finish_reason: tool_calls` with `arguments {"value": 7}` for a tool schema — the rail is usable by
  the harness, not just for chat.
- `or:pi-e2e-2026-11-29` `pi -p "Reply with exactly: FREE_PATH_OK" --model
  openrouter/nvidia/nemotron-3.5-lightning:free` printed `FREE_PATH_OK`: the free rail works through
  pi end to end, not only through curl.
- `or:key-limit-2026-11-29` `GET /api/v1/key` on this account returns
  `free_model_daily_requests {used: 0, limit: 1000, remaining: 1000}` and `is_free_tier: false`. 1000
  requests/day is the ceiling *because* the account has lifetime credit; the 50/day figure applies
  only to accounts that never bought credit. Free is metered, not unlimited.
- `or:truncation-2026-11-29` A probe at `max_tokens: 32` returns `finish_reason: "length"`, an empty
  content and no tool_calls; at `256` the same request returns the call. A probe budget that truncates
  a reasoning model reports a working rail as dead — the bug the live probe caught in this run.
- `or:fidelity-2026-12-29` Re-measured the tangential "tool-call fidelity vs deepseek-v4.1-flash"
  with `research/rr/free-toolcall-fidelity.py` (n=5 single-call prompts, expected integer
  argument, both models concurrently): free `nvidia/nemotron-3.5-lightning:free` **5/5** tool calls
  correct, median **1.7 s**; paid `deepseek/deepseek-v4.1-flash-1017` **5/5**, median **0.4 s**.
  Fidelity is equal at this n; **latency is 4.3x** — the free rail is a cost rail, not a speed rail.
  Limit: 5 items, one hop, one schema — this is not a benchmark, and a multi-turn chain is untested.
- `pi-burn-2026-11-29` remaining credit sampled at **$42.93** (`pi-offline status`), above the $1.00
  floor, so nothing flipped today: the free state is armed, not engaged.

- `or:supersedes-new-google-models` — today's earlier digest (`research/rr/new-google-models-
  on-openrouter.md`) concluded from two Google `:free` 429s that the $0 tier "does not serve is not
  capacity a row can plan around". That holds for those two endpoints only: 8 of the other 10 serve,
  and one of them calls tools through pi. The narrower claim is the correct one.

## Tangential (2x)
- tangential: free models as the *bulk* rail while credit exists — from free-cloud-models-on-openrouter
  — could delete the paid residue that `bin/local-batch` escalates to cloud, at 1000 req/day.
- tangential: free-model tool-call fidelity vs deepseek-v4.1-flash — from
  free-cloud-models-on-openrouter — could change per-task model routing for subagents/delegate.
  **Measured 2026-12-29** (`or:fidelity-2026-12-29`): 5/5 vs 5/5, 1.7 s vs 0.4 s — equal fidelity,
  4.3x slower, so routing stays on the paid model and the free rail stays emergency-only.
- tangential: provider withdrawal of `:free` endpoints — from free-cloud-models-on-openrouter — two of
  ten were already broken today, so the middle state must never be the last state (local stays).
- tangential: 50 req/day for accounts without lifetime credit — from free-cloud-models-on-openrouter —
  a refill mistake could silently cut the rail by 20x; the mode must report its metering.

## Systems impact
- `bin/pi-offline` — change — evidence `or:toolcall-2026-11-29`, `or:pi-e2e-2026-11-29`,
  `or:key-limit-2026-11-29` — engage() now prefers the free rail and only then the CPU rail; marker
  gains `state: free|local`.
- `tests/pi-offline.sh` — change — evidence `or:truncation-2026-11-29` — three stubs pin: free rail
  wins at the floor, a 200-with-empty answer is DOWN, both-dead refuses to flip.
- `settings.json` default model — change (only inside the floor hysteresis) — evidence
  `or:key-limit-2026-11-29` — sessions, text dispatch, task runs and delegate inherit a $0 model.
  — the 1000/day budget is the reason this was not done in the same commit.
  would spend a request per publish for a state that is off in the paid state.

## Loops
- loop: free-rail-engage — metric: `free_ready()` on bin/pi-offline returns True against the live OpenRouter key (measured True 2026-11-29) — falsifier: it returns False twice in a row while `/api/v1/key` still reports remaining free requests, i.e. the default free model was retired — guard: `sh tests/pi-offline.sh` (38 checks, run twice, identical output) — probe: none — the guard command is the probe and it runs offline — cadence: agenda row `credits-watch` (1h) already runs `pi-offline sync`, the only path that engages

## Debate
- FOR: a $0 rail with tools and 1M context keeps the whole harness (subagents, text dispatch, compaction)
  working at full speed for 1000 requests/day, where local costs 1-3 min/turn — measured
  `or:pi-e2e-2026-11-29` vs the local rail's 1,409-token prompt at ~7 tok/s.
- AGAINST: it is one vendor's promotion, 2/10 endpoints were already failing today
  `or:free-probe-2026-11-29`, and it is metered `or:key-limit-2026-11-29` — making it the only
  emergency rail replaces "no credits" with "no credits and no free model either".
- decision: keep — because the free state is *first* in a cascade whose last state is still local, and
  the downgrade is measured (a 200-with-empty answer flips it to CPU in one `sync`), so the AGAINST
  cost is one degraded turn rather than an outage.

## Test
- red: `pi-offline engage` at the floor flipped straight to local, and a probe at `max_tokens: 32`
  reported the live free rail as dead (`free_ready() -> False` while curl with 256 tokens returned a
  tool call) — green: `sh tests/pi-offline.sh -> 38 ok, exit 0`, run twice with identical output.
- tester: host — technique: fault — a stub returning HTTP 200 with `finish_reason: "length"` and empty
  content is treated as DOWN (case 2b: default downgrades to `Llama-3.2-3B-Instruct-Q4_K_M`).
- tester: host — technique: recovery — both rails dead (`engage` exit 1, default untouched, both deaths
  named: "free rail: acme/free-1:free did not answer … paid default is dead and so is local").

## Implementation
- path: `bin/pi-offline` — check: `bin/pi-offline status` (prints `free openrouter/nvidia/
  nemotron-3.5-lightning:free`, `state paid`, credit $42.93) and `bin/pi-offline sync --check` (rc 0)
  — status: done
- path: `tests/pi-offline.sh` — check: `sh tests/pi-offline.sh` (38 ok, deterministic) — status: done
- path: `research/rr/free-toolcall-fidelity.py` — check: run it, rc 0 at >=4/5 free tool calls
  (measured 5/5, 1.7 s; paid control 0.4 s) — status: done
