# MoE and disk-paged models — the two architectures this CPU can and cannot run

Moved out of SKILL.md 2026-12-13: measured detail a session reads only when choosing a model,
not on every invocation (the step budget is 8,000 tokens; `bin/pi-skill-budget`).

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

