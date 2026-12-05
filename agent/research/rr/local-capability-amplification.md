# local capability amplification

status: done
date: 2026-11-28
method: seed brief (owner text, `Documents/inbox/local-capability-amplification.md`) -> primary sources (HF model API + this host) -> one measured smoke run

Decision this flips: whether the local path stays "batch target only" (`delegation/policy.md` § local, `skills/local-models`) or gains a bounded background **worker arm** that may spend hours of unattended wall-clock to produce an independently verified artifact. The number that flips it: 4B PQ2_0 holding ≥2 tok/s decode over 3 reps at ≤2.0 GB peak RSS, **and** ≥1 frozen task family where local-plus-verifier reaches the hosted accepted rate. 4B PTQ1_0 at 2.05 tok/s already clears the throughput half, so throughput alone no longer decides — the harness does.

## Research

Round 0 (frame). The brief distinguishes *local inference cost reduction* from *local capability amplification*: hold task quality constant, measure how far a harness raises a weaker model. The decision above is the smallest version of that: does a small model on this CPU clear the latency floor at which a background arm is even thinkable? Latency is the binding constraint here, not quality — a 900 s interactive ceiling vs a 6 h background budget is the whole design space.

Round 1 (primary, verified 2026-11-28 with `curl https://huggingface.co/api/models/prism-ml/Ternary-Bonsai-2-4B-gguf?blobs=true`, HTTP 200, `gated:false`):
- `prism-ml/Ternary-Bonsai-2-2B-gguf` — Q2_0 0.55 GB, PTQ1_0 0.43 GB, PQ2_0 0.52 GB, mmproj-BF16 0.67 GB; lastModified 2026-11-04.
- `prism-ml/Ternary-Bonsai-2-4B-gguf` — Q2_0 1.21 GB, PTQ1_0 0.95 GB, PQ2_0 1.15 GB, PQ2_0-MTP-Q8_0 1.27 GB, DFlash2-BF16 1.58 GB.
- `prism-ml/Ternary-Bonsai-2-9B-gguf` — Q2_0 2.56 GB, PTQ1_0 2.00 GB, PQ2_0 2.42 GB, PQ2_0-MTP 2.68 GB.
- `prism-ml/Ternary-Bonsai-2.5-27B-GGUF`, `thinkingmachines/Inkling-2-Mini` — repos exist (200); the brief's own caveat stands: advertised active/dense-trit sizes are not resident RAM. Already on disk and already over budget: `~/models/Inkling-2-Mini-UD-IQ1_S.gguf` 7.76 GB on a 7.8 GB box with 1.75 GB swap already in use.
- `PrismML-Eng/Bonsai-demo` returned **401** (private/renamed) — the format-compatibility page the brief cites is not readable anonymously; format claims are GAPS, not fact.

Round 1 (host, measured): 2 cores / 4 threads i7-3520M, 7839 MB RAM, 5352 MB available, 1751 MB swap used before any model load; `llama-cli` and `llama-bench` present at `/usr/bin`; no `llama.cpp` build tree under `$HOME`. Existing baseline models: Qwen2.5-1.5B Q4_K_M 1.12 GB, Llama-3.2-3B Q4_K_M 2.02 GB, Ornith-1.5-9B IQ2_M 3.61 GB.

Round 1 (measured, already on record — memory #480, 2026-11-25, prism-b12178 fork at `~/opt/prism-llama`, `-t 4`, AVX1): 9B PQ2_0 (2.4 GB) 2.37 tok/s prompt / 1.95 tok/s gen; 9B PTQ1_0 1.28/0.56 (dense trits are slower here — unpacking cost); 4B PTQ1_0 1.66/2.05; 4B PQ2_0 4.09 tok/s prompt but **0.68 tok/s gen on a single rep, unconfirmed**. Mainline `llama-cli` refuses PTQ1_0/PQ2_0 with `invalid ggml type 143`; the fork is ~2x mainline on PQ2_0 but *slower* on Q2_0 (0.43 vs 0.98), so the runtime is format-specific and a single binary is not a frontier. All the ternary weights are already on disk (`~/models/Ternary-Bonsai-2-{2B,4B,9B}-*.gguf`, 2026-11-24), so stage 0 is a repeat, not a download.
- **Measured this run (2026-11-28, prism-b12178, `-t 4`, AVX1, `llama-bench -p 128 -n 48 -r 1`): 4B PQ2_0 pp128 = 4.09 ± 0.00 tok/s, tg48 = 0.39 ± 0.00 tok/s** — the 4B PQ2_0 generation number is real now and it is *worse* than the 0.68 outlier, so PQ2_0 is out for any worker: 300 generated tokens ≈ 13 min. The only ternary worth a worker arm is 4B **PTQ1_0** (2.05 tok/s gen, #480). Generation, not prompt, is the constraint on this box.
- A first version of `repeat4b.sh` exited **rc 0 while measuring nothing** (`/usr/bin/time` is not installed here; systemd recorded 31.8 s, 4.6 s CPU, `ok:true`). Fixed to `set -euo pipefail` + a `python3 -c` parse of the bench JSON, so a bench with no rows exits 1. That false green is the argument for the brief's "trusted controller derives fields from execution records" — `pi-done` trusting rc 0 is exactly how a green measures nothing.
- Earlier measurement path: `local-frontier/2026-11-28/repeat4b.sh`, detached as `pi-done` job (see `pi-done log`) — 3-repeat `llama-bench` plus a 96-token completion on 4B PQ2_0 under the fork, to settle the 0.68 tok/s number. A first attempt via mainline Q2_0 (`measure.sh`, job j72782698) was **cancelled** once #480 showed mainline cannot load these formats; the `.part` download was deleted, nothing shipped from it.

## Tangential (2x)

- tangential: bonsai-format-compat-401 — from local-capability-amplification — the compatibility doc is unreadable anonymously, so "mainline Q2_0 from b11556" is unverified here; if Q2_0 turns out to need a newer runtime than this host's `/usr/bin/llama-cli`, the whole ternary plan shrinks to "use the 3B we already have".
- tangential: worker-arm-vs-scheduler-row — from local-capability-amplification — a background worker arm and the existing `local-audit.timer` are the same machine (unattended local inference); if the arm cannot beat `local-batch`'s input/output contract, it should be a flag on that tool, not a new subsystem (remove-first).

## Systems impact

- `research/rr/local-capability-amplification.md` — create — evidence HF API sizes above — the frame and the falsifier for the arm.
- `local-frontier/2026-11-28/repeat4b.sh` — create — evidence j10271855 — 3-rep bench + completion + peak RSS on the fork, the stage-0 probe; `measure.sh` (mainline Q2_0, j72782698) is kept only as the negative result that mainline cannot load these formats.
- `skills/local-models/SKILL.md` — change (pending numbers) — evidence GAPS on format — a ternary row only after measured tokens/s and peak RSS exist; not before.
- `delegation/policy.md` — change: none yet — evidence `local/*` refusal in `pi-delegate run` — a worker arm keeps the existing refusal until a measured task family justifies a separate route.

## Loops

- loop: local-frontier-fit — metric: reported `n64_decode tok/s` and `max RSS MiB` per candidate GGUF, from `pi-done log` rows of `repeat4b.sh` runs — falsifier: 4B Q2_0 under 3 tok/s decode or over 2.5 GB peak RSS ⇒ no background worker arm on this host this year; the arm becomes an escalation tier instead — guard: `bash tests/local-frontier.sh` (pins that the probe exits 1 on a missing model and on a bench with no rows, and that two runs on one model are byte-identical) — cadence: none — only re-probe when a new candidate lands; the decision is keep, so no timer — probe: bash $HOME/.pi/agent/tests/local-frontier.sh

## Debate
- FOR: the brief's three-way split is correct and cheap to test: better models, better harness, and verified programs that remove work from inference permanently are separable, and only the second is free. This host already has the pieces (`local-gen`, `local-batch`, Laya, `local-slim.ts`, `pi-done`, `pi-sandbox`), and a 4B at 1.21 GB fits the free-RAM figure measured today (5352 MB available), so stage 0 costs one download and one bench, not a rebuild. Program synthesis is the part with real leverage: a 40-line Python reducer that runs in seconds is exactly the `pi-tool` doctrine, and a local model writing such tools is a capability that survives model retirement.
- AGAINST: the brief optimises a resource that is not this machine's bottleneck. Measured today: 1.75 GB swap already in use at idle, 2 cores, and `/usr/bin/llama-cli` with no build tree — any ternary format needing a newer runtime turns stage 0 into a compile job on a 4-thread CPU with a mechanical disk. And "background time is free" is false in the only currency that matters here: a 6 h local job that ends in `defer` spends the window in which a cloud call would have shipped, which is why `delegation/policy.md` treats local as a batch target. The brief also concedes its own weakest point: no objective oracle exists for most of the families it lists, and local agreement is not correctness (memory #449: two agreeing sources were systematically wrong for 13 days). Without a trusted verifier per family, the arm measures its own optimism.
- decision: keep — because 4B PTQ1_0 at 2.05 tok/s gen clears the throughput half, but the other measured candidate (4B PQ2_0) is 0.39 tok/s (300 tokens ≈ 13 min) and 0 of the frozen task families has a local-plus-verifier accepted rate, so the local path stays a batch target and no bounded worker arm is added this year.

## Test
- red: the first `repeat4b.sh` exited rc 0 while measuring nothing (`/usr/bin/time` is absent here; systemd recorded 31.8 s, 4.6 s CPU, `ok:true`) — green: `bash tests/local-frontier.sh` — output: `ok local-frontier: 3 probe modes pinned (missing model, empty bench, valid bench) and reruns byte-identical`; the probe exits 1 on a missing model and on a bench that emits `[]`, the exact false green.
- tester: redteam — technique: access — `PrismML-Eng/Bonsai-demo` returned 401 anonymously, so the brief's runtime claim is unverified; mainline refuses PTQ1_0/PQ2_0 here (`invalid ggml type 143`, memory #480), so the claim is true only for a newer build than `/usr/bin/llama-cli`. Size claims were re-read from the HF API, not the brief.
- tester: tester — technique: oracle — the 4B Q2_0 fit arithmetic (1.21 GB weights + KV at 2048 ctx on 4 threads vs 5352 MB available and 6264 MB free swap) reproduces as a fit estimate, but tokens/s cannot be derived, which is why the bench runs detached.
- NOT RUN in the 2026-11-28 pass (budget): step-2 debator pair, step-3 guard fault-injection, stage-1 corpus over frozen real tasks — filed as task #670 and run 2026-11-30 (below).
- Measured 2026-11-30 (task #555, `selfimprove/local-arm`, frozen corpus `908217405ba81ee2`, 6 tasks × 3 arms, 649 s, llama-server peak RSS 1577 MiB, zero hosted calls): arms B 0/6 and C 0/6 accepted, **arm D 1/6** (only `accounting-sum`: program synthesized and run, 5 calls, 35.8 s, oracle match `5728612`). Reproduced 2026-12-01: `accounting-sum`/D accepted again, 6 calls, 122 s. B and C submitted confident wrong integers (`14456` for `5728612`) or abstained; D exhausted its 8-step budget on the other five. Two false greens were found and are now refusals: a dead router scoring 0/18 as capability (now `REFUSE`/`ABORT`, exit 3) and an arm-D run with no program written-and-run (now `INVALID`, exit 4). The verifier half works on every row; the capability half is the constraint, and 1/6 does not clear a worker arm.

## Implementation
- path: `local-frontier/2026-11-28/repeat4b.sh` — check: `bash tests/local-frontier.sh` — status: done
- path: `tests/local-frontier.sh` — check: `bash tests/local-frontier.sh` (3 modes, reruns byte-identical) — status: done
- path: `selfimprove/local-arm/` (task #555, stages 1–3) — check: `bash tests/local-arm.sh` (corpus hash, regeneration determinism, oracle self-check, drift refusal, wrong-answer rejection, dead-runtime refusal, zero-hosted rows) — status: done; README carries the measured table
- path: `tests/local-arm.sh` — check: `bash tests/local-arm.sh` — status: done
- path: `research/rr/local-capability-amplification.md` — check: `bin/pi-research check` — status: done

Decision unchanged (keep): local stays a batch target and no bounded worker arm is added. The 1/6 accepted rate is the measurement the decision was waiting for; it confirms rather than revises it.

## GAPS

- 4B PQ2_0 decode: 0.68 tok/s on one rep vs 4.09 prompt — the repeat (`repeat4b.sh`) decides whether the usable size is 4B or 9B; either way both are background-class only.
- Peak RSS under a *sustained* local run — measured 2026-11-30/12-01 (pilot, 649 s): llama-server VmHWM 1577 MiB; a single-task reproduction read 1618 MiB. Swap pressure under the arm was not separately sampled.
- Whether a small model can hold a typed-action contract (list_dir/read_excerpt/write_file/run_check/submit) without grammar-constrained decoding — measured 2026-11-30: 1.5B did hold it on `accounting-sum` (wrote a program, ran it, submitted its stdout) and degenerated to step exhaustion on the other five with an 8-step budget; the schema was enforced structurally by the worker, not by `response_format` (constrained mode is opt-in and was off). Open: steps-vs-quality curve at larger budgets, and whether 3B/4B raises the accepted rate enough to matter.

## Sources

- `https://huggingface.co/api/models/prism-ml/Ternary-Bonsai-2-{2B,4B,9B}-gguf?blobs=true` (2026-11-28, sizes above)
- `https://huggingface.co/api/models/thinkingmachines/Inkling-2-Mini`, `.../prism-ml/Ternary-Bonsai-2.5-27B-GGUF` (200), `.../PrismML-Eng/Bonsai-demo` (401)
- host: `free -m`, `nproc`, `/proc/cpuinfo`, `ls ~/models`, `which llama-cli llama-bench` (2026-11-28)
- owner brief: `~/Documents/inbox/local-capability-amplification.md`

## Re-measured 2026-12-02 (instrument dated, INC-126)

The load-failure lines above were measured on llama.cpp build 12359; `bin/pi-instrument check llama.cpp`
on 2026-12-02 answers `fresh llama.cpp local 12925 upstream 12926 [live]`, and `llama-cpp-pacman local
12359 upstream 12926 — behind by 567`. Re-run today on both binaries, the claim splits in two:

- **Q2_0 loads** — `llama-cli -m ~/models/Ternary-Bonsai-2-2B-Q2_0.gguf -p hi -n 1 -c 64` exits 0 on
  build 12359 *and* b12925 (`ftype: Q2_0`), so "mainline cannot load these formats" was wrong for Q2_0
  and is scoped to the PQ2_0 type below.
- **PQ2_0 does not** — `Ternary-Bonsai-2-4B-PQ2_0.gguf` exits 1 on both: `tensor 'token_embd.weight'
  has invalid ggml type 142. should be in [0, 44)`. The fork is still the only loader for that type,
  which is what the stage-0 probe actually measured.

So the digest's negative result stands for PQ2_0 and not for Q2_0; the interval between them was a
model-format claim that nobody re-dated.
