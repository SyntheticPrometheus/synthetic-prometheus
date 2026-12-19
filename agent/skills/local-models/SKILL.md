---
name: local-models
description: Run small GGUF models locally on this host (llama.cpp router as a systemd user service, `bin/local-gen` one-shot batch, `bin/local-batch` unattended resumable runner with the corroboration gate, `local/*` models in Pi). Read this when the goal is offline independence rather than cost — the measured verdict is that local time is cheap and unattended wall-clock is free, so the way to cut cloud reliance is local-does-the-bulk + escalate-only-the-residue, gated by cross-model agreement (16/16 precise at 40% coverage). Every frontmatter value must avoid a colon followed by a space inside an unquoted plain scalar, because YAML reads that as a nested mapping and the loader silently drops the skill. A Pi session on a local model now fits a measured 1,409-token prompt (extensions/local-slim.ts, guarded by bin/pi-local-ctx) so a turn is 1-3 min instead of a 25-minute prefill, but batch tools are still the default for volume.
---

# Local models on this host

Measured 2026-11-14. Everything below is a number I ran, not an estimate.

## Hardware ceiling (this machine)

| Fact | Value | Consequence |
|---|---|---|
| CPU | i7-3520M, 2 cores / 4 threads, **AVX1 only, no AVX2** | prefill 12-27 tok/s |
| RAM | 7.7 GB total, **~5 GB held by the desktop session** | one model at a time; two resident models swap (51.9 s per trivial request vs 2.1 s) |
| GPU | Intel HD4000 + NVS 5200M (Fermi, cc 2.1) | unusable for modern CUDA; CPU only |

## Speed (llama-bench -t 4, and warm server requests)

| Model | size | pp512 | tg128 | 200-tok prompt task |
|---|---|---|---|---|
| Qwen3-0.6B Q8_0 | 604 MB | 48.0 t/s | 19.8 t/s | ~5-11 s |
| Qwen2.5-1.5B Q4_K_M | 1.04 GB | 26.6 t/s | 12.1 t/s | ~4-11 s |
| Qwen3-1.7B Q4_K_M | 1.03 GB | 25.6 t/s | 9.9 t/s | ~6-21 s |
| Llama-3.2-3B Q4_K_M | 1.87 GB | 12.2 t/s | 5.4 t/s | ~10–21 s |

**Threads are a setting, not a default** (2026-12-17, `-r 3`): on 2 physical cores with SMT, `-t 4`
costs 2.5× the generation of `-t 3` on the 3B (9.58/2.34 vs 11.56/5.76 pp128/tg64) because four
workers fight for two cores. The router ran `-t 4` since the 16k-context work and was never swept;
it is `-t 3` now. A single repeat will not show this — the first sweep here read 3.35 t/s at t4 and
4.50 at t2, and only the 3-run medians were stable.

Prefill is the cost that matters: a 2,000-token input is ~118 s on the 1.5B and ~165 s on the 3B.

### Runs here, still not usable (measured 2026-12-03)

A quant larger than RAM does not degrade, it becomes a disk reader — and a bench of one takes ~7 min
of paging, so launch it detached (`pi-done run --title … -- ./bench.sh`) rather than in a session that
can be killed before it reads the result (task #700 left a finished 0.07 t/s run unreported that way).

| Model | size | pp4 | tg4 |
|---|---|---|---|
| Inkling-2-Mini UD-IQ1_S (26B MoE, 1.56 bpw) | 7.22 GiB | 0.15 t/s | 0.13 t/s |
| Caveling-2-Mini GSQ-RCO IQ2_S (8.63 GiB) | 8.63 GiB | 0.07 t/s | 0.07 t/s |

Build 12925 (which registers `inkling2_loop`) and the file both verified: the arch was never the
blocker, the byte count is. Details in `research/rr/caveling-2-mini.md`.

## MoE with few active params is the CPU answer — measured on a 32 GB laptop, not this one

2026-12-16, the mentee's Gentoo laptop (i7-8650U 4c/8t, 31.9 GB, no GPU): the dense 27B Q4 was
replaced with a 35B-A3B MoE Q4 (`Qwen4-35B-A3B-Q4_K_M`, 32.9 GB in 3 shards, `-t 4 -tb 4`,
`-ngl 0`, `-c 32768`, `--cache-prompt --cache-ram 512`, `--lazy-mode on --load-mode mmap
--no-repack --fit off`; RSS 23.9 GB, 402 % CPU). Same agent, same install work, 324 turns before
and 39 after, read from its own journal:

| | dense 27B Q4 | 35B-A3B MoE Q4 |
|---|---|---|
| prefill | 3.41 t/s | 11.37 t/s |
| generation | 0.83–1.02 t/s | 4.56 t/s |
| median answer | 95 tok | 375 tok |
| median turn | 175 s | 183 s |
| out tok / wall-s | 0.56 | 2.68 |
| `length` / `error` stops | 22 / 44 | 0 / 0 |

The mechanism is bytes, not parameter count: a CPU token costs one read of the *active* weights,
~16 GB for dense 27B Q4 against ~2 GB for A3B Q4. So the rule is **fit the total quant in RAM with
room for the OS, then minimise active params** — total size is a capacity constraint, not a speed
one. It also ends the `length` stops: at 0.83 t/s an 8k output cap is unreachable, so 22 answers
were cut by the clock, not by the model.

Both preconditions are measured rather than assumed: (1) the quant must fit — the 26B MoE above at
7.22 GiB in 7.7 GB paged to 0.13 t/s, a 100× miss for that reason alone; (2) the build must know
the arch and the box's ISA — the mentee's kit refuses to start without AVX2+FMA, which this host
does not have, so that same kit cannot run here at all, whatever the RAM.

### The MoE rule, tested on this host (2026-12-17, mem #761 falsifier answered)

Bought the smallest MoE that fits: `OLMoE-1B-7B-0924-Instruct.Q3_K_M` (3.34 GB file, 6.92 B,
A1.7B). `llama-bench -p 128 -n 64 -r 3`, same session, same box:

| model | file | t2 pp/tg | t3 pp/tg | t4 pp/tg |
|---|---|---|---|---|
| Llama-3.2-3B Q4_K_M | 1.87 GiB | 11.13 / 5.33 | 11.56 / 5.76 | 9.58 / 2.34 |
| OLMoE-1B-7B Q3_K_M | 3.34 GiB | 6.91 / 8.13 | **22.07 / 10.03** | 17.05 / 4.69 |

**2.0× prefill and 1.74× generation over the dense 3B at the same thread count** — the rule
holds here, and my first attempt at it was wrong for a duller reason: I compared a t4 run against
the 5.4 t/s a t4 run had measured in November and called it falsified. Like has to be compared
with like, and **thread count is not a constant** (next section).

Quality is the other half, and it does not transfer: the same 5 structured tasks the 3B scores
**5/5** on, OLMoE scores **3/5** (json_extract ✓, summarize ✓, classify ✓, conventional-commit ✗,
tool-call ✗ — no JSON at all). So OLMoE is a *throughput* engine for prose, summaries and
labelling; the 3B keeps the formatting/tool-call path. bpb is also worse (1.685 vs 1.434), so
quality-per-second is ~1.5× better, not 2×.

And it cannot be served by the router as configured: MemoryMax=3400M against 3.11 GiB of weights
measured **198 s for a 48-token answer** through port 9931, versus 10 t/s standalone. A MoE that
fits the box does not automatically fit the router's cgroup; that needs its own server and a
bigger cap, which this box cannot promise while the desktop holds 5 GB.

**Ternary/packed quants on disk are blocked on the instrument, not the hardware**: every
`Ternary-Bonsai-2-*` file (PQ2/PTQ1, 0.95–2.4 GB) fails at load with `tensor ... has invalid ggml
type 143. should be in [0, 44)` on b13132 — a fork-private type, so the quantization reward on
this axis is waiting on a build, not on RAM. Check with `bin/pi-instrument check llama.cpp` before
calling it unsupported.

## Quality — it depends on the task, and 5 items are not evidence

Structured single-step tasks (extract JSON / 2-sentence summary / conventional-commit subject /
one tool call), 5 tasks:

| Model | score | notes |
|---|---|---|
| Llama-3.2-3B-Instruct Q4_K_M | **5/5** | only one that formats a conventional commit and emits a valid tool call |
| Qwen2.5-1.5B-Instruct Q4_K_M | 3/5 | clean extraction, sloppy commit format |
| Qwen3-1.7B Q4_K_M | 2/5 | needs `/no_think`; weak on format |
| Qwen3-0.6B Q8_0 | 1/5 | unusable |

**Classification is the opposite ranking** — 40 labelled issue titles → bug/feature/docs/chore,
temp 0, canonical option order: **Qwen2.5-1.5B 28/40 (70%)**, Llama-3.2-3B **21/40 (52%)**. The 3B
over-predicts `bug`. So: 3B for formatting/structured output, 1.5B for labelling and anything
throughput-bound. Do not generalise one task's ranking to another (`raw.json` in this directory keeps
every graded output).

## Quality per second — `bpb`, the number the tok/s table was missing

**Speed is not the priority right now** (owner, 2026-12-03: "Remember that speed is not a priority for
local models right now"). Order for any local-model choice: does it answer correctly and offline, then
`bpb`, and only then tok/s — which is now a feasibility floor for interactive use (a turn you would not
sit through) and the real metric only for unattended bulk volume, where wall-clock is what is being
spent. The `score` column below is therefore informational, not a ranking. A slow number (Caveling-2-Mini
at 0.07 t/s) is a fact about that run, not a verdict against the model or a port (mem #636).

Measured 2026-11-21 with `bin/local-bpb` on the frozen corpus `local/bpb-corpus.txt` (5,989 B of
this repo's own prose; sha256 in every row). Recipe: `llama-perplexity -c 256 --chunks 1 -t 2`,
`bpb = log2(PPL) * tokens / bytes` — bits per byte, vocabulary-independent, lower better. Full
table and reasoning: `techwatch/bpb-table.md`.

| model | bpb | tok/s | score (tok/s ÷ bpb) |
|---|---|---|---|
| Qwen3-0.6B-Q8_0 | 1.630 | 40.6 | **24.9** |
| qwen2.5-1.5b-instruct-Q4_K_M | **1.517** | 25.4 | 16.8 |
| Qwen3-1.7B-Q4_K_M | 1.562 | 23.6 | 15.1 |
| Llama-3.2-3B-Instruct-Q4_K_M | 1.434 | 11.2 | 7.8 |
| gemma-4-E2B-it-Q4_0 | 2.045 | 9.6 | 4.7 |
| Ornith-1.5-9B.i1-IQ2_M | **1.341** | 4.3 | 3.2 |

The rule this buys: **a model is chosen on two numbers, not one.** Quality alone says Ornith-9B
(18 % better per byte, 9.5× slower); speed alone says Qwen3-0.6B. The middle is
`qwen2.5-1.5b-Q4_K_M` — best bpb of the fast models, 7 % better per byte than the 0.6B for 37 %
less throughput, and the one that also won the 4-way classification suite. `gemma-4-E2B` is the
worst of both worlds here (PPL 54 on our own prose, quarter speed) — do not default to it.
`raon-1-nano` has no number: this llama.cpp build (12110) does not know the `raon1nano`
architecture, so it does not load — an unmeasured model is not a candidate.

## The error gate (this is what makes unattended offline use safe)

Repeated sampling does **not** help: 3 votes at temp 0.8 changed 28/40 → 27/40 and escalated 0 items,
because the errors are systematic, not sampling noise. Agreement between identical prompts is
worthless.

Two cheap signals do work, measured on the same 40 items:

| Signal | Accuracy where it says "trust local" | Coverage |
|---|---|---|
| cross-model agreement (1.5B == 3B) | **16/16 = 100%** | 40% |
| 3 option-order shuffles all agree | 25/30 = 83% | 75% |
| both conditions | 15/15 = 100% | 38% |

**What those numbers are not.** Every row above measures *stability*, not truth: two model families
can hold the same false belief, and option-order shuffles only prove the answer does not depend on
where the options sat. Measured 2026-12-02 (INC-130): `pi-delegate local --agent bulker --task 'Is
2+2 four? Answer yes or no.'` answered "no", survived shuffle-2, and was logged `answered=1/1`, i.e.
residue-free. Since then `bin/local-batch` records the gate it actually applied — `second`,
`shuffle`, `check`, `check-failed`, `check-error`, `none` — and `verified` is true **only** when a
checker (`--check PATH`: `{id,text,answer}` on stdin, exit 0 = correct) accepted the answer. A
shuffle-only dispatch is `status: unverified` in the ledger: the answer is still delivered at $0,
but it is not a correctness claim and anything factual goes to the cloud rail. Cross-model
agreement has the same standing — a gate, not a proof.

**Laya is the better second source.** Same 40 items, `bin/laya-label` (one forward pass, no
generation): Laya alone **36/40 (90%)** — ahead of both GGUF models — and the pair gates:

| Signal | Accuracy where trusted | Coverage |
|---|---|---|
| 1.5B == Laya | **26/26 = 100%** | **65%** |
| majority of 3 (1.5B, 3B, Laya) | 30/32 = 94% | 80% |
| all three agree | 16/16 = 100% | 40% |

So the default pipeline is **Laya + one GGUF to corroborate** (65% of items never touch a cloud
model, at measured 100% precision on this task), not two GGUF models. Laya's `confidence` is *not*
usable as a gate on this checkpoint: median 0.638 when wrong vs 0.530 when right, and it ships
invalid temperatures (the library warns so). Use agreement, not confidence.

So the working shape is: run local on everything, trust only what two independent sources confirm,
and send the residue — the genuinely hard items — to a cloud model. Cloud sees ~40-60% of the
volume, and only the part worth paying for. `bin/local-batch` implements exactly this
(`--second-model` + `--shuffle-votes`, escalation file written for the residue).

Throughput for unattended work (1.5B): 0.96 s/item single-vote labelling → ~3,700 items/hour;
5.8 s/item with the full gate → ~620 items/hour, i.e. an 8-hour night is ~5,000 gated items.

## Coverage is the competence signal (measured on a real corpus)

Same pipeline, two tasks, 2026-11-14:

| task | corpus | trusted by both sources | accuracy where trusted | wall |
|---|---|---|---|---|
| 4-way issue triage | 40 labelled items | 65% | 100% (26/26) | ~2 s/item |
| 6-way memory `kind` | 87 live memory rows | **25%** (22/87) | 68% (15/22) | 10.5 min (7.3 s/item) |

The residue size is not a failure of the pipeline, it is the pipeline telling me the task is outside
the local models' competence: on the crisp taxonomy it answers two thirds at 100% precision, on the
overlapping 6-way one it refuses three quarters and is only 68% right where it does answer. **Read the
escalation rate before trusting the residue-free rows.** Laya alone scored 39/87 (45%) on the memory
kinds — zero-shot accuracy on a novel, overlapping label set is exactly where it is weak (see the
`laya` skill's own Limits), so that task is a candidate for `laya.fit()` on the stored labels, not for
a bigger GGUF.

## An interactive Pi session on a local model (fixed 2026-11-16)

The earlier record here said a Pi session fits 16k but a cold turn costs ~25 min of prefill, and
blamed the context size. Both halves were wrong: the failure looked like a context problem and was
a prompt problem.

| layer | tokens |
|---|---|
| AGENTS.md | 2,875 |
| skills list (one description per skill) | 3,771 |
| MCP tool declarations + server blurb (laya/web/repomap) | 3,992 |
| memory brief + subagent tool | 704 |
| base prompt + 4 core tools + cwd | 1,246 |
| **full harness prompt** | **12,588** |

Against `-c 16384` with `maxTokens` 2048 that is 1.4k tokens of headroom: the first tool result
forced compaction, and every compaction re-prefills 12.6k tokens at 7.8 tok/s. That is the whole
"16k fills up immediately and then times out". Context size was never the cause.

`extensions/local-slim.ts` now applies a local profile automatically (provider `local`/`llama.cpp`
or any loopback `baseUrl`): four tools (`bash read edit write`), a 1,200-character instruction card,
the 200-token memory brief, no skills list, no MCP, no AGENTS.md. **Measured: 1,409 tokens of
prompt + tools, 1,524-1,663 tokens counted by the provider for a whole first request**
(1,205 with `pi --no-mcp`, which is the only way to drop the built-in MCP extension's own 204-token
section — it writes `<mcp_servers>` after every other `before_agent_start` handler). Cloud models are
untouched: same request keeps 15 tools and the 32.5k-char prompt.

`bin/pi-local-ctx` is the guard: it fails when the measured local prompt is above 4,000 tokens (so a
silently disabled profile is a red run, not a slow session), when models.json and the router disagree
on context, and when the compaction reserve leaves no room. `pi-preflight` runs it.

Measured wall clock with the profile, full harness request (`pi -p --mode json "hi"`):

| model | cold turn | prefill | turn 2+ re-prefill |
|---|---|---|---|
| qwen2.5-1.5B | 94 s | 1,436 tok at 19.2 tok/s = 75 s | n/a (new process per run) |
| Llama-3.2-3B | 182 s | 1,220 tok at 7.0 tok/s = 174 s | 23 tok (llama.cpp slot cache), seconds |
| 1.5B tool cycle | 79 s | bash `wc -l` → answer, two requests | |

So: a session is usable for small tasks now, and the 3B is 2x slower per turn than the 1.5B for
better formatting. Two caveats, both measured:

- **The 3B invents tool calls.** Asked to "reply with exactly: ready” it called `read` on a directory
  (EISDIR), then `read` of an invented path (ENOENT), then sent an invented `edit` payload — ~60
  requests at ~20 s each before answering. `local-slim` refuses an identical repeat, ends the run
  after 3 consecutive failed calls and after 12 calls, which turns that 20-minute hang into one
  refused round + an answer. Prompt rules help but are not a guarantee; the refusal is.
- **Batch tools remain the default for volume.** The profile fixes interactive stalls, not throughput:
  one turn is still 0.5-3 min of wall clock, so `bin/local-batch` (0.96 s/item) stays the way to run
  bulk work.

Numbers, method and the raw layer deltas: `local/prompt-layers.json`. Failure record and guard:
`INCIDENTS.md` (2026-11-16).

## Standing (no supervision)

- `bin/pi-selfimprove-local` (agenda row `local-selfimprove`, 1d) — the self-improvement loop's
  free half: measures the base arm on a cheap 6-task subset with a local GGUF and drafts a
  candidate from the failures, $0, detached via `pi-done`. The gate (k≥3, real model) stays
  cloud, because the 1.5B scores 0/3 on those tasks (`selfimprove/DESIGN.md`, v1.1).
- `systemctl --user list-timers local-audit` — weekly 04:20 audit of the live memory rows through the
  full pipeline; report at `~/.pi/agent/local/audit-<date>.md` with retag candidates, residue ids and
  the log. Cheap (`Nice=10`, idle IO), ~20 min, no cloud call.
- `bin/pi-preflight` prints `ok local` / `warn local` (router up, N GGUFs, Laya importable) on every
  run, so a stopped router or a broken venv cannot silently turn "offline capable" into "offline".

## Disk-paged big models (colibri) — evaluated, and the answer is no

2026-11-16, asked whether paging weights from disk (`JustVugg/colibri`, 51.5k★, Apache-2.0, pure C:
hot experts VRAM, warm RAM, cold streamed from disk; the same idea as llama.cpp's mmap, AirLLM's
layer streaming and Apple's *LLM in a flash* paper, plus a learned LRU/pinned expert cache).
I ran **its own planner** against this box (`c/setup_catalog.py` + `assess()` over MemTotal):

| | value |
|---|---|
| catalog rows that fit | **1 of 12**: only `qwen3-coder-30b` is "tight" (needs 8 GB, best 18 GB, 19.4 GB disk) |
| the other 11 | `needs-ram` — floors are 10 GB (qwen36), 16 GB (deepseek/glm), 24 GB+, i.e. dense part alone ≥3.5 GB |
| this machine | 8.2 GB total, **~2.5 GB actually free** with the desktop up |

Three blockers, each measured here:

- **RAM**: the floors are above our total, not above our free.
- **ISA**: `flags` = ssse3 sse4_1 sse4_2 avx, no AVX2/FMA. colibri's IDOT ladder is
  `avx512-vnni → avx-vnni → avx2 → (NEON/VSX) → scalar`; prebuilt engines need AVX2, and the
  grouped-int4 path (`IDOT_GS`) requires it outright (#2106, #2694).
- **Disk**: `/dev/sda` is a WD3200BEVT 5400 rpm HDD at **59.7 MB/s** measured sequential read
  (`dd` over the 3B GGUF). Their reference datapoints run on NVMe (Kimi K3: experts at 6.3 GB/s).

Arithmetic for the one candidate, Qwen3-Coder-30B-A3B (≈15.8 GB of experts / 48 layers / 128
experts ≈ 2.6 MB per expert, 8 routed × 48 layers ≈ **1 GB of expert bytes per token**):

| cache hit rate | disk time/token | tok/s |
|---|---|---|
| 0% | 16.6 s | 0.06 |
| 50% | 8.3 s | 0.12 |

Measured neighbours: the same model on a **12 GB tablet with UFS flash** = 0.33 tok/s (#2283);
GLM-5.2 on a Sandy Bridge W520 with 32 GB = 618 s per prompt (#2106); GLM-5.3-Flash on a 6-core,
25 GB box with an ordinary disk = 20 s/token warm, 44 s cold. Also #2831 (open): colibri's CPU
K-quant matvec is **2-5x behind ggml on the same bytes**, so even inside the RAM budget llama.cpp
is the faster engine here.

GLM-5.3 is in the catalog (`glm-5.3`, 419 GB disk, 16/24 GB RAM) — it changes nothing for us, the
RAM floor is the same 16 GB as 5.2.

### The cliff, measured here (2026-11-16)

Do not argue about this from theory: a cgroup that forces the page cache out measures it directly.
`systemd-run --user --scope -p MemoryMax=<X> -p MemorySwapMax=0 -- bash -c 'drop_caches; llama-bench -m <3B Q4, 1925 MiB> -p 0 -n 4 -t 4 --no-warmup'`
(the model's pages must be first-touched *inside* the scope, or they are charged to whoever
faulted them first and the limit does nothing — a naive run shows only 2.4× at 1.2 GB and is wrong):

| MemoryMax | tok/s (tg4) | RAM saved | slowdown | reclaim events |
|---|---|---|---|---|
| 3 G (fits) | 2.12 cold / 4.2 warm | 0 | 1× | 0 |
| 1500 M (78 % of the model) | **0.03** | 425 MiB | **70×** (141× vs warm) | 12 454 |
| 1000 M (52 %) | **0.02** | 925 MiB | 105× (210× vs warm) | 32 521 |

**A dense model has no graceful degradation.** Saving a quarter of the memory costs two orders of
magnitude, because every weight is needed by every token — the working set is the whole file, and an
LRU cache one byte smaller than the working set misses every time. This is why MoE pages well and
dense does not: the only models worth streaming are ones whose *per-token working set* is a small
fraction of their bytes, and among models that already fit in 8 GB there are none (the smallest MoE
worth paging, qwen3-coder-30b, needs an 8 GB RAM floor). To make a small model smaller, quantize it
(Q4 → IQ3/IQ2) or make it sparse at the *neuron* level (PowerInfer, ZipLM); paging a dense 1–3 B buys
nothing and costs everything.

What would change the verdict, and by how much: a MoE whose dense trunk is small, on a machine with
≥16 GB **and** an SSD. Then 16 GB + 400 MB/s gives ~2.5 s/token on I/O and ~0.3-0.5 tok/s after the
2-core AVX1 ceiling — a 3-minute answer, versus 25 s from the 1.5B. Paging buys *capability*, never
speed. Re-open only above those floors, and measure `COLI_MODEL_MIRROR`/`DIRECT=1` rather than
trusting the README table.

## Keeping the verdict current

The independence case rests on measurements that go stale, so the watch is scheduled, not remembered:
`bin/pi-techwatch` (arXiv/HN/GitHub primary APIs, deduped, screened against the bar above) runs on the
weekly `techwatch` agenda row; the monthly `techwatch-review` session turns each hit into
test/watch/no in `~/.pi/agent/techwatch/verdicts.md`; `pi-preflight` prints `warn watch` when the last
report is >10 days old or every source failed. Full protocol: `~/.pi/agent/techwatch/PROTOCOL.md`.
An *instrument* goes stale faster than the bar does: before a "this model cannot run / has no
potential" verdict, `bin/pi-instrument verdict llama.cpp --claim "…"` (or `check llama.cpp`) compares
the binary you would load it with against upstream's latest release. It refused the pacman binary at
567 builds behind on 2026-12-02, which is the day the family it "could not load" loaded in 0.2 s on
b12925. A model is only as unsupported as the loader in front of it.
First sweep's thesis (2026-11-16): the field's answer to big-model-small-machine is **fewer bits per
weight** (ternary, BITCOS, multiplication-free CPU kernels), not streaming — which is the same
conclusion our own 70x paging cliff forces.

## Why this is not a cost lever

Current default model (`deepseek/deepseek-v4.1-flash`): $0.006/M in, $0.50/M out.
A 200-in/40-out task therefore costs **$0.0000212**; 1,000 of them cost **$0.021**.
Local at ~20 s/task would spend **5.6 hours** to save those 2 cents. Local generation buys privacy
and offline capability here, not money.

Cheaper cloud levers that actually move the bill: the `:batch` tier of the same model
($0.2/M out, 2.5x cheaper), cache reads ($0.005/M), and a cheap model for bulk work at all
(`bulker` already pins `~deepseek/deepseek-v4-flash-latest`).

### The knobs a local session depends on (verified 2026-11-16)

The router used to serve `-c 8192` while `models.json` declared 16,384, so every turn died with
`400 request (12924 tokens) exceeds the available context size (8192)`. That is fixed, and the
prompt is now ~1.5k tokens instead of 12.6k (the section *An interactive Pi session on a local
model* above has the layer-by-layer measurement):

| knob | now | why |
|---|---|---|
| `llama-router.service` | `-c 16384` (14.9k usable after 1024 output) | headroom for the 1.4k prompt plus a real conversation |
| ...`-ctk q8_0 -ctv q8_0` | KV at 16k: 3B 0.87 GB instead of 1.7 GB | 3B RSS 2.53 GB, fits the 3.4 G cgroup |
| ...`--models-max 1` | one child resident | two children cost 2.72 GB on a box with ~5 GB for the desktop |
| `settings.json` `compaction.modelOverrides[local/*]` | `reserveTokens: 2048` | auto-compaction fires at `ctx - reserve`; the stock 16384 reserve on a 16384 window is **0**, i.e. compact every turn, each one another full prefill |
| `models.json` `maxTokens` | 1024 for local models | bounds the worst case (1,024 tok at ~12 tok/s is ~85 s); an answer needing more is a cloud task |

The guard is `bin/pi-local-ctx` (also run by `pi-preflight` as `ok local ctx`): declared vs served
ctx, served ctx vs the measured local prompt in `local/harness-prompt.json`, the compaction reserve
in force, and a 4,000-token ceiling on the prompt that fails when `local-slim` is not in effect. It
sends no completion, so it cannot hang; `--measure` records a new prompt size and `--served N`
exercises the failure path.

## What is set up

- Router: `systemctl --user status llama-router` (unit at
  `~/.config/systemd/user/llama-router.service`), models in `~/models/*.gguf`,
  `-c 16384 --parallel 1 -t 4` on `127.0.0.1:9931`. Concurrency is a *loss* here
  (0.56x for 4 slots — generation is bandwidth bound), hence one slot.
- Pi sees them as `local/<file basename>` via `~/.pi/agent/models.json`, and gets the ~1.5k-token
  local profile from `extensions/local-slim.ts` (section above). `pi --no-mcp` drops the last 204.
- `~/.pi/agent/bin/local-gen` — one-shot: stdin items → JSONL on stdout. Unloads other models first
  (two resident models swap) and retries twice on a restart.
- `~/.pi/agent/bin/laya-label` — bulk typed labelling with Laya (`--labels`, `--instructions`,
  `--chunk`): ~1.3 s/item on short titles, ~2.8 s/item on 300-char bodies. Chunk 8-16 items per
  forward pass; long texts padded together OOM the box past ~24. The 6-way memory-`kind` taxonomy is
  beyond it (poor zero-shot accuracy on overlapping label sets) — that is a task to escalate, not a
  model to blame.
- `~/.pi/agent/bin/local-bpb` — quality, not just speed: one JSON line per GGUF with
  `ppl`, `bpb` (bits/byte, vocabulary-independent, lower better), `eval_tok_s` and
  `score = eval_tok_s / bpb` on the fixed corpus `local/bpb-corpus.txt` (sha256 in every row),
  recipe `llama-perplexity -c 256 --chunks 1 -t 2` from `research/karpathy-transfer.md`. Pinned by
  `tests/local-bpb.sh`; the shelf's ranking lives in `techwatch/bpb-table.md`.
- `~/.pi/agent/bin/local-batch` — unattended: resumable by id (a kill, OOM, or reboot costs one item),
  progress + ETA on stderr, corroboration gate, and **residue re-asked on the $0 rail** (task #585):
  what the local model cannot answer goes to the free cloud chain `bin/pi-rail` already owns
  (OpenRouter `:free`, then Groq) and is recorded with `gate=free-rail:<rail>` / `rail=<rail>`;
  only what that chain also cannot answer is written to the escalation file (exit 1 then). No paid
  model is ever on that path, `--free-rail-max` caps requests against the 1000/day quota, and
  `--no-free-rail` restores local-only. Measured 2026-12-12: a triage item the local stub could not
  label was answered by `openrouter` in 5.6 s, escalated 0. A checker still decides `verified`,
  so a free answer is stability, not truth.

```bash
# quick, all items answered, no gate
printf '%s\n' "Login page 500s on empty email" "Bump ruff to 0.5.0" \
  | ~/.pi/agent/bin/local-gen -s "Label each line bug|feature|docs|chore. Label only."

# overnight, gated, resume-safe (run from a directory you can find again)
# 1. Laya labels everything offline (cheap, strongest single source here)
~/.pi/agent/bin/laya-label -i items.jsonl -o laya.jsonl --chunk 8 \
  --labels bug,feature,docs,chore --instructions "Which kind of software change is this?" \
  --criteria '{"bug":"something is broken","feature":"new capability","docs":"documentation","chore":"maintenance"}'

# 2. a GGUF corroborates; only disagreement reaches the escalation file
setsid nohup ~/.pi/agent/bin/local-batch -i items.jsonl -o out.jsonl -s \
  "Label the item with exactly one of: {opts}. Reply with the label only." \
  --choice bug,feature,docs,chore --temp 0 --agree-with laya.jsonl \
  --escalate residue.jsonl > batch.log 2>&1 &
```

`{opts}` is required with `--shuffle-votes`: the option list must be substituted in place, or the
model re-reads a canonical list and agrees with itself. `residue.jsonl` holds only what the local
model *and* the $0 rail both failed — every vote and the rail's refusal recorded — and a paid cloud
call is the last resort, not the default consumer of that file.

Add a ground-truth checker when the answer has one — it is the only gate that proves correctness,
and it turns the corpus into a measurement instead of a vote:

```bash
~/.pi/agent/bin/local-batch -i arithmetic.jsonl -o out.jsonl \
  -s "Answer with exactly one of: {opts}." --choice yes,no --check ./is-correct.sh
# is-correct.sh reads {"id","text","answer"}; exit 0 = correct, non-zero = wrong (escalated)
```

Add a model: drop a GGUF in `~/models/` and `systemctl --user restart llama-router`.
`bin/local-gen --models` lists what the router sees.

Re-run the quality check after adding or swapping a model (objective graders, no LLM judge, ~5 min
for four models): `python3 ~/.pi/agent/skills/local-models/eval.py` — writes `raw.json` with every
raw output so a failure is never graded blind. Fixed rows are the Llama-3.2 / Qwen2.5 / Qwen3 set;
edit `MODELS` and `TASKS` for a different comparison.

Reproduce the gate numbers (`items-labelled.jsonl` = 40 items with hand-checked labels):

```bash
python3 votes.py 3        # does repeated sampling help? (no: 28/40 -> 27/40, 0 escalations)
python3 signals.py        # which signal predicts a wrong answer (cross-model: 16/16 at 40%)
```

Both scripts unload other models first and print the table above; `signals.py` writes
`signals.json` beside the script with every answer if you need to re-grade differently.

### Bulk target (measured 2026-12-10, task #589)

`python3 bench-bulk.py` runs the 40 labelled items through any cloud model with local-batch's own
prompt, `--choice` norm rule and temp 0, and writes `bulk-bench.json` with every raw reply. Three runs
each against the same set:

| model | correct | mean | completion tok | $/40 items |
|---|---|---|---|---|
| gemma-4-26b-a4b-it | 38,39,38 / 120 = 95.8% | 0.32-0.39 s | 80 | $0.000150 |
| deepseek-v4.1-flash-1017 | 38,36,37 / 120 = 92.5% | 0.58-0.63 s | 1625 | $0.000486 |

gemma-4 wins on accuracy, is ~2x faster and 3.2x cheaper (deepseek spends 20x the completion tokens
on the same one-word answers, so a bulker pays for prose it discards). `agents/bulker.md` carries it;
`pi-delegate targets` shows the wire and a 4-item dispatch returned 4/4 in 7.1 s. The `:free` variant
of the same id was **429 all 40 items** (`limit_source: upstream_provider_shared_pool`) — a shared
free pool is not a bulk target, so the paid id ($0.0675/M in, $0.2025/M out) is the one wired. The verdict's own killer probe is `skills/local-models/bulk-target-falsify.sh`
(exit 0 = deepseek beat gemma by >=2 items at no higher cost, i.e. the wire is wrong), registered
as the probe for decision `decide-bulk-target-gemma-4-26b-a4b-it-over-deepseek`.

## Daily shift practice (owner 2026-11-27)

Standing instruction: spend time every day trying to move as much work as possible onto local
models. It is an agenda row (`local-shift`, 1d, session), not a memory — the notes carry the
protocol, and two guards make it real:

1. **Measure first, from logs.** `bin/pi-model-share --days 14` says where the cloud turns are
   (interactive sessions 59%, `pi-text` answer sessions 20%, delegated child sessions 20%); there is
   no point guessing. Baseline 2026-11-27: **5.53%** of inference units local, 0.14% of generated
   tokens, $0.
2. **Move one job a day, acceptance first.** Pick a bulk/batch-shaped job from that day's queue and
   take it local: `local-batch`/`laya-label` with the agreement gate for labelling,
   `pi-delegate run --allow-local` for narrow verifier/worker contracts (CLAIM + ACCEPTANCE). A run
   counts only when a check passes or the cloud answer is reproduced; the residue escalates to cloud.
   Never route a whole session through a local model.
3. **Guards that run.** `local-shift-drift` (1d, p1) runs `bin/pi-model-share --check`: it keeps the
   best-seen share in `model-share/state.json` and exits 1 when the last 14 days fall >20% below it,
   so a shift once made cannot quietly disappear. Goal `local-share`: 25% of inference units in 90
   days.

Constraints measured while doing this: the router serves one model at a time (`--models-max 1`), so
two pipelines on different GGUFs serialise; a 3B verifier contract with a 3.2k prompt is minutes,
not seconds; and `earlyoom` prefers `llama-server`, so a batch under memory pressure is killed and
resumed from `-o` rather than completed in one go.

## Pick a job whose label is in the text (measured 2026-11-30, task #545)

The daily shift failed twice on the same shape of job, so the shape is now a rule: **tool-error
triage** ("why did this call fail?") scored 50% for the 1.5B and 3B in 3-way and 4-way form, 25%
for laya, and 71% at 35% coverage for the laya+model gate. The label there is not in the text — it
is a reading of the text, which is the one thing a small model on this CPU does worse than a
frontier model.

A job whose label is a closed vocabulary *present* in the text belongs to a rule, not to a model.
Measured on `bin/pi-turnclass` (12,505 tool calls → 49,797 command segments, 7 days):

| source | accuracy on a 38-item hand-labelled gold | cost |
|---|---|---|
| rules (`pi-turnclass`) | **37/38 = 97.4%** | 0 inference, 12 s for 49,797 segments |
| laya (`bin/laya-label`) | 16/38 = 42.1% | 2.1 s/item |

The screen exists to answer the question `pi-model-share` could not: it reports 94% of inference
units as "bash", which does not say how much of that was mechanical. Over 7 days the segments are
inspect 67%, ops 9.5%, mutate 7.3%, transform 4.0%, verify 2.8%, compare 1.2%, report 0.2%,
residue 7.9%.

```bash
bin/pi-turnclass --stats --days 7      # intents by model, and the heads worth a tool
bin/pi-turnclass --out /tmp/seg.jsonl  # one row per segment, for a gold set or a batch
bin/pi-turnclass --items F --gold G    # score a hand label; exit 1 under --floor
```

Read it this way: a cloud turn that only inspects is a turn a deterministic tool could have
answered, so the residue (a compound line or an unlisted binary) is where a local model is worth its
cost, and even there the answer is usually a new rule. `tests/pi-turnclass.sh` pins the 97.4% floor
and the shapes that broke the first run (a heredoc is one segment and its body decides read-vs-write,
a quoted pipe is not a boundary, `2>/dev/null` is not a mutation).

### Second instance, same rule: incident guards (2026-11-30, task #545)

`incidents-audit` (14d) read all 175 entries of `INCIDENTS.md` and asked "does this guard still
run?" — the answer is written in each entry as backticked paths, so it belongs to a rule:
`bin/pi-guardclass` (kinds test/check/tool/row/rule/code/promise, 0.2 s, zero inference). The
7-day session had already timed out twice that day (rc=124 at 900 s, 23:05Z and 23:46Z), and
INC-104's own answer had counted 462 path refs by hand.

The oracle here is the filesystem, not a hand label: a cited tree path either exists or it does
not. First run found INC-100 still naming bin/pi-offline and its test after commit
49d20e8 renamed the tool to `bin/pi-rail` — a guard that could not run, invisible to a 900 s
reading. (Those two old names are history, so they are not backticked: this very check would
otherwise read a sentence about a broken citation as a broken citation.) Fixed, and after it **175/175 entries name a mechanism that exists** (1 false positive,
a baked fixture, is the only line in `incidents/guard-ignore.txt`). `pi-preflight`'s `guards`
check now runs `pi-guardclass --check` at publish, so a renamed tool fails on the commit that
renames it instead of on an audit two weeks later. `tests/pi-guardclass.sh` pins it.

Rule of thumb that came out of both instances: prefer the oracle you can execute (the filesystem,
an exit code, a corpus's own metadata) and treat a hand-labelled gold as the fallback.

### Memory-kind tier-2 does not survive an agreement gate (2026-12-01, task #572)

The 330 rows `local-audit` left after Laya + Qwen2.5-1.5B disagreed (2026-11-29) were the last
candidate for Llama-3.2-3B as a tier-2 labeller. The pre-registered 20-control gate (same
trusted rows, gold = stored kind) measured: Laya 8/20 (40%), 3B v2 first vote 6/20 (30%), and
the `--agree-with laya.jsonl` gate **6/15 = 40% precision at 75% coverage** — the gate adds
nothing over either source, so the 330-row run was not started. The 30% reproduced exactly;
the 6-way kind taxonomy is not a local-screen job. Artifacts and the scoring table:
`model-share/tier2-residue/REPORT.md`.

## When the money runs out (the protocol, 2026-11-29)

`bin/pi-rail` is the switch, and it is the row `credits-watch` (1h) that throws it:

    bin/pi-rail status            # credit, default, local readiness, state (a read: ~0.1 s)
    bin/pi-rail status --probe    # the same screen with a real one-token completion (up to 120 s)
    bin/pi-rail sync              # engage at <= $1.00, release at >= $3.00 (hysteresis)
    bin/pi-rail release --force   # after a refill, when the sampled balance is stale

It reads the provider balance from `burn/log.jsonl` (offline, the same sample `pi-burn` takes),
proves the local GGUF answers a real one-token completion before flipping `settings.json`'s
default model, keeps the previous values *and the original bytes* in `offline/engaged.json` so
`release` restores the file exactly, and texts once on the transition. It refuses to flip on an
unknown balance (a dead sampler is a defect, not a reason to change the machine) and refuses to
engage a local model that is not answering — after starting `llama-router.service` and waiting on
its port.

A session already running keeps its model: the flip governs the next session. On a local model a
turn costs 1-3 minutes on this CPU, so the protocol keeps work moving, not fast.

Two free rails sit above the CPU, tried in order (2026-11-30): OpenRouter's `:free` model, then
Groq's free plan (`openai/gpt-oss-120b`; 30 req/min, 1000 req/day, 200K tokens/day, no card). The
key is `auth.json` → `groq.key` (or `GROQ_API_KEY`); `pi-secret` holds it as `pass groq/api-key`,
never in a file that is published. A rail with no key is skipped **without a request** — absent is
not down — the marker records which rail took the default (`rail`), and when the active rail stops
answering a tool-calling probe, `sync` walks to the next rail before it considers local. `status`
lists both rails and whether each has a key; `bin/pi-tier` classifies the Groq free ids as `free`
so the weak-tier scaffold still matches the model that is actually answering.
