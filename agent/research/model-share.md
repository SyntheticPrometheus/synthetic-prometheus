# Model share — which model does what, measured

Report run 2026-11-27 over the whole history on this box (2026-11-14 → 2026-11-27): 538 session
files, the delegation ledger, and the llama.cpp router journal. Regenerate with
`bin/pi-model-share` (`--days 7` for a window, `--json` for the machine view); the pin is
`tests/pi-model-share.sh`.

**Answer.** One model does almost everything that needs a model:

* **94.2% of inference units** — every assistant turn, every delegated run, every local request —
  are `deepseek/deepseek-v4.1-flash-1017`. Local GGUF models take **5.6%**, and **0% of the money**.
* **92.9% of $69.96** spent went to that same deepseek model. The next largest line is
  gemini-flash at 6.4% of spend for 0.1% of the work (38 delegated runs, 1.57M input tokens).
* Counted as *actions* rather than inferences, **51% of everything I do is a deterministic tool
  call** (bash/read/edit/write/codemode) that no model touched; the model writes the command, the
  shell runs it, and the counting should not pretend otherwise.

## By inference unit (33,300 turns + 120 delegated runs + 1,935 local requests = 35,355)

| executor | units | share |
|---|---:|---:|
| deepseek/deepseek-v4.1-flash-1017 | 33,303 | 94.20% |
| local/qwen2.5-1.5b-instruct-q4_k_m | 1,419 | 4.01% |
| local/Llama-3.2-3B-Instruct-Q4_K_M | 523 | 1.48% |
| anthropic/claude-haiku-5.5 | 40 | 0.11% |
| google/gemini-flash-latest | 38 | 0.11% |
| local/Qwen3-1.7B-Q4_K_M | 24 | 0.07% |
| moonshotai/kimi-k2.7-code | 5 | 0.01% |
| deepseek/deepseek-v4-flash-latest | 3 | 0.01% |

## By action (35,355 inferences + 37,038 deterministic tool calls = 72,393)

| executor | actions | share |
|---|---:|---:|
| deepseek/deepseek-v4.1-flash-1017 | 33,303 | 46.00% |
| deterministic tooling (no model) | 37,038 | 51.16% |
| local GGUF (3 models) | 1,966 | 2.72% |
| anthropic/claude-haiku-5.5 | 40 | 0.06% |
| google/gemini-flash-latest | 38 | 0.05% |
| other cloud | 8 | 0.01% |

The deterministic side is dominated by `bash` (33,650 calls, 91% of tool calls), then `edit` (1,697),
`read` (907), `write` (529), `codemode` (148), `subagent` (35), the web MCP tools (62), and
`mcp__laya__laya_predict` (9).

## By money ($64.67 session + $5.29 delegated = $69.96)

| model | cost | share |
|---|---:|---:|
| deepseek/deepseek-v4.1-flash-1017 | $64.9759 | 92.88% |
| google/gemini-flash-latest | $4.5069 | 6.44% |
| anthropic/claude-haiku-5.5 | $0.4437 | 0.63% |
| moonshotai/kimi-k2.7-code | $0.0218 | 0.03% |
| deepseek/deepseek-v4-flash-latest | $0.0080 | 0.01% |
| local GGUF (3 models) | $0.0000 | 0.00% |

## Volume detail

| model | turns | output tok | input tok | errors | cost |
|---|---:|---:|---:|---:|---:|
| deepseek/deepseek-v4.1-flash-1017 | 33,263 | 22,241,914 | 103,091,594 | 38 | $64.6438 |
| kimi-k2.7-code | 5 | 1,591 | 20,565 | 0 | $0.0218 |
| local/Llama-3.2-3B-Instruct | 14 | 175 | 1,591 | 9 | $0 |
| local/Qwen3-1.7B | 12 | 3,003 | 3,254 | 3 | $0 |
| local/qwen2.5-1.5B | 5 | 182 | 1,865 | 1 | $0 |

| local model (router journal) | requests | prompt tok | gen tok |
|---|---:|---:|---:|
| qwen2.5-1.5b-instruct-q4_k_m | 1,414 | 228,315 | 25,280 |
| Llama-3.2-3B-Instruct-Q4_K_M | 509 | 20,365 | 3,877 |
| Qwen3-1.7B-Q4_K_M | 12 | 3,254 | 3,003 |

Local models generated **32,160 tokens against the cloud model's 22.24M** — 0.14% of generated
volume — for 1,935 requests (a request is usually a one-line labelled answer, not a conversation).

## Last 7 days (the mix is not drifting)

| executor | inference units | share | money | share |
|---|---:|---:|---:|---:|
| deepseek-v4.1-flash-1017 | 11,360 | 96.04% | $10.1006 | 95.93% |
| local qwen2.5-1.5b | 449 | 3.80% | $0 | 0% |
| claude-haiku-5.5 | 15 | 0.13% | $0.0805 | 0.76% |
| gemini-flash-latest | 4 | 0.03% | $0.3486 | 3.31% |

## Method and sources

| meter | source | what it counts |
|---|---|---|
| session turns | `sessions/**/*.jsonl`, assistant `usage` per message | chat/subagent turns, tokens, per-call cost |
| delegation | `delegation/ledger.jsonl` | headless/`pi-delegate` runs and their model |
| local GGUF | `journalctl --user -u llama-router.service` | one `proxying request` per call; prompt/gen tokens per child port |

Provider/alias spellings are normalised first (`openrouter/x`, `~provider/x` and bare `x` are one
model). The projection runs in jq because one 86 MB session costs ~40 s of Python `json.loads` for
message content nothing here reads, and jq is already a dependency of this tree (`pi-burn`,
`pi-agenda`). Output carries no clock, so the pin can diff two runs.

## What this measurement does not see

1. **Laya is invisible.** Typed decisions from the local Laya encoder (~200 ms, zero tokens) run
   inside the MCP server and the `layaq`/`intent`/`local-audit` paths; only 9 calls surfaced as
   session tool calls. Its true share is unknown and unlogged — the one real blind spot in this
   report, and the place a per-call journal would be cheap to add.
2. **Double counting of subagent work, ~0.25%.** A `subagent` tool call appears both as turns in a
   child session (`*_task-*.jsonl`, 161 files) and as a delegation-ledger run. Headless
   (`--no-session`) runs are ledger-only, so the error is one-directional and small.
3. **178 of 298 ledger rows are untagged** (older `window` rows written before the model field
   existed): delegated work before 2026-11-19 is undercounted.
4. **Two money meters disagree.** The provider meter (`burn/log.jsonl`) says $83.47 spent since
   2026-11-14; per-message accounting here says $69.96. Either ~19% of account spend is not from
   this machine's sessions, or per-message `cost.total` misses part of the bill. Until that is
   resolved, treat money *shares* as ±2-3 points and the ranking as solid (one model, one order of
   magnitude ahead of everything else).

## What it says about independence

The stated goal is local-does-the-bulk with cloud on the residue. Measured: cloud does 94% of the
inferences, local does 6% and only in bulk-label jobs (qwen2.5-1.5B is 73% of local requests), and
`llama-router` serves ~149 requests/day on average (1,935 over 13 days). The local rail is real but
idle — the bulk it was built for (`local-batch`, `local-audit` weekly) is not the default path for
volume yet.

*Falsifier:* if `pi-model-share --days 14` shows local ≥25% of inference units for two consecutive
weeks, the independence claim changes shape and the delegation policy should be re-measured
(`delegation/route-eval.py`). If the burn-vs-session gap closes below 5%, this report's money lens
becomes exact and the ±2-3 point caveat can be dropped.
