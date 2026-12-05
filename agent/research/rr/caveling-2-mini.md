# caveling-2-mini

status: done
date: 2026-12-02
method: vendor post + HF model/tree APIs + two llama-bench runs on build 12925; every claim carries an id

## Research

- `caveman.so/news/introducing-caveling-2-mini` — Caveling-2-Mini is Inkling-2-Mini post-trained to skip self-check loops: 100.5% of base accuracy at `xhigh` on 9 benchmarks with 43.1% fewer reasoning tokens, 1.71x time-to-answer, 2.12x faster to two working games (167,655 tok/19.5 min vs 336,715/41.3 min) — the win is tokens, not weights.
- `caveman.so/news/introducing-caveling-2-mini` — base is a looped MoE of 26.4B total / 3.4B active, 1M context, native NVFP4/MXFP8; every published number was measured on RTX PRO 6000 Blackwell, so nothing about CPU paging transfers.
- `hf:caveman-so/caveling-2-mini` — 26,388,646,440 parameters (BF16 1.93B + F8 4.08B + U8 20.38B), usedStorage 20.27 GB, Apache-2.0, arch `Inkling2LoopForConditionalGeneration` (`inkling2_loop`); the finetune leaves architecture, tokenizer and chat template unchanged, so it costs exactly what the base costs to hold.
- `hf:caveman-so/caveling-2-mini-GGUF` — official llama.cpp quants: `Caveling-2-Mini-Q4_K_M.gguf` 18,398,579,616 B (17.1 GiB) and NVFP4 18,233,040,256 B; the only sub-GB file is a 404 MB speculative draft (`dspark-…-Q8_0`), not the model.
- `hf:roicsein/caveling-2-mini-iq4nl-q8attn-gguf` — best-quality third-party quant `caveling-2-mini-IQ4_NL-Q8_0.gguf` = 15,357,634,848 B (14.3 GiB).
- `hf:jimbothigpen/Inkling-2-Mini-Caveling-GSQ-RCO-GGUF` — smallest Caveling GGUF anyone ships: `…IQ2_S-attnQ8_0.gguf` 8.6 GiB (and IQ3_S/Q2_K_XL 9–10 GiB); there is no 4–6 GB Caveling anywhere, unlike the base model's custom 3.9–5.6 GB ladder.
- `host:llama-cli build 12359 (b1b770d90d)` — `llama-cli -m ~/models/Inkling-2-Mini-UD-IQ1_S.gguf -n 4 -c 256 --no-warmup` exits 1 in 0.2 s: `unknown model architecture: 'inkling2_loop'`; the 7.3 GB IQ1_S on disk since 24 Nov had never been loadable, yet `/v1/models` advertised it.
- `host:free` — 7,839 MB total, 4,960 MB available with the desktop up (techwatch log), 60 MB/s disk: the 8.6 GiB IQ2_S needs paging for the whole session, and 17.1 GiB cannot enter RAM at any point.
- `hf:caveman-so/caveling-2-mini?expand[]=inferenceProviderMapping` — `{}`: no hosted Caveling. `openrouter:thinkingmachines/inkling-2-mini` is $0.06/$0.24 per M (2.5x cheaper output than the current default), so the cheap way to feel this family is the base model on the paid rail, not the finetune locally.

## Tangential (2x)

- tangential: router-registry loadability guard — from caveling-2-mini — a local model the binary cannot load was advertised for 8 days; a header-vs-known-arch check in `pi-preflight` would shrink that class to zero and it costs no model load.
- tangential: inkling-2-mini on OpenRouter as the cheap default — from caveling-2-mini — $0.06/$0.24 with 1M context is 2.5x cheaper output than `deepseek-v4.1-flash`, and the 43% token cut only exists on a model nobody hosts, so the base is the only testable proxy.

## Systems impact

- `~/models` (llama-router `--models-dir`) — remove — evidence `host:llama-cli` — `Inkling-2-Mini-UD-IQ1_S.gguf` moved to `~/models/unloadable/`; after `systemctl --user restart llama-router` the id is gone from `/v1/models` (14 → 13).
- `research/rr/caveling-2-mini.md` — create — evidence `hf:caveman-so/caveling-2-mini` — this digest is the citable answer for the next person who sees the launch post.
- `tests/local-registry.sh` + `bin/pi-preflight` — create — evidence `host:llama-cli` — filed as task #697; the fix above is one file move and does not stop the next unloadable download.
- `settings.json` default model — change (not shipped) — evidence `openrouter:thinkingmachines/inkling-2-mini` — a $0.06/$0.24 candidate for the modelgate, not a swap this turn.

## Loops

- loop: caveling-local-fit — metric: smallest public Caveling GGUF bytes fixed at 8.6 GiB (`hf:jimbothigpen…IQ2_S`) against 4.96 GB available RAM (`host:free`); it is 1.7x over free memory and 2x over the box with swap — falsifier: a Caveling quant ≤ 4.5 GiB appears, or installed llama.cpp gains `inkling2_loop` **and** a generation run on this host beats 2 tok/s — guard: `tests/local-registry.sh` (filed, task #697) — probe: none — the claim is a static byte comparison against `free`, and the load probe (`techwatch/inkling2-probe.sh`) is the part that can actually be wrong — cadence: techwatch (7d).

## Debate

- FOR: 43.1% fewer reasoning tokens at 100.5% accuracy is the exact currency of a CPU-only box, the 8.6 GiB IQ2_S fits RAM+swap in principle, and one arch patch to llama.cpp would make the whole Inkling family local.
- AGAINST: the installed binary refuses the arch in 0.2 s, IQ2_S of a 26B MoE is quality-destroyed (the vendor's own accuracy claim is for full precision), and the 3.4B "active" figure is FLOPs, not resident bytes — the 26.4B must be paged past a 60 MB/s disk for every turn.
- decision: revert — because 8.6 GiB smallest quant vs 4,960 MB available is a hard no before quality is even discussed, and the load probe already recorded the same negative on 2026-11-25.

## Test

- red: `llama-cli -m ~/models/Inkling-2-Mini-UD-IQ1_S.gguf -n 4` → `unknown model architecture: 'inkling2_loop'` (exit 1, 0.22 s) while `curl -s localhost:9931/v1/models` listed that id.
- green: `curl -s localhost:9931/v1/models | python3 -c "import sys,json;print([m['id'] for m in json.load(sys.stdin)['data']])"` → 13 ids, `Inkling-2-Mini-UD-IQ1_S` absent; the file is at `~/models/unloadable/Inkling-2-Mini-UD-IQ1_S.gguf` (7.3 GB, re-downloadable).
- tester: self — technique: oracle — the 26.4B × 1.06 bpw ≈ 8.6 GiB arithmetic was recomputed from the HF tree sizes, and the load attempt was run twice (0.13 s and 0.22 s).

## Implementation

- path: `~/models/unloadable/Inkling-2-Mini-UD-IQ1_S.gguf` — check: `curl -s localhost:9931/v1/models | grep -c Inkling` → 0 — status: done
- path: `tests/local-registry.sh` (guard for the class) — check: task #697 — status: filed

## Re-measured 2026-12-02 (owner challenge: the tool gap was real)

- `host:llama.cpp b12925` prebuilt `llama-b12925-bin-ubuntu-x64.tar.gz` ships `libggml-cpu-ivybridge.so` and its
  `src/llama-arch.cpp` registers `inkling2`/`inkling2_loop`; `ggml.h` at b12925 also has `GGML_TYPE_Q2_0` (line 261),
  which is what the GSQ-RCO quants require. The installed pacman `llama-cpp 1.0.0-1` is build 12359 and lacks all of it —
  the earlier "unknown model architecture" negative was a **stale binary**, not the model.
- `host:llama-bench -m Inkling-2-Mini-UD-IQ1_S.gguf -p 4 -n 4 -r 1 -t 4` on b12925 → backend
  `libggml-cpu-ivybridge.so` loaded, `pp4 0.15 t/s`, `tg4 0.13 t/s` (7.22 GiB, 26.07 B params, 1.5625 bpw).
  So the family RUNS here; it is 7.7 s/token, and the smallest Caveling quant (8.63 GiB GSQ-RCO IQ2_S) is larger again.
- `host:dd iflag=direct` on that GGUF → 37.5 MB/s. 3.4 B active params at 1.56 bpw ≈ 0.66 GB/token of expert traffic,
  which is the 0.13 t/s: it is disk-bound, and the same arithmetic applies to every Caveling quant.
- `hf:shinmegamiboson/Inkling-2-Mini-LookAtMyQuant-3.9-5.6GB` — the only sub-8 GiB packaging is MLX/Apple-Silicon only
  (`pip install lookatmyquant`, `runtime_mlx`), 3.9 GB in RAM + 5.6 GB streamed, tuned for 3 GB/s NVMe.

## Measured: the real Caveling quant on build 12925 (task #700, 2026-12-03)

The tool gap was the only thing standing between "unloadable" and "measured", so it was closed and the
8.63 GiB quant was fetched and benchmarked cold.

- `host:gguf` — `~/models-unloadable/caveling/Inkling-2-Mini-Caveling-GSQ-RCO-IQ2_S-attnQ8_0.gguf` =
  9,275,328,128 B (8.63 GiB), GGUF v3, 704 tensors, 66 KV pairs, `general.architecture=inkling2_loop`,
  `general.file_type=28` (IQ2_S), `general.size_label=128x1.8B`, 24 blocks, embed 2304, 128 experts.
  Header parsed with a stdlib reader, not llama.cpp's own report, so the arch claim is the file's.
- `host:llama-bench b12925` — `cd ~/.local/opt/llama-b12925 && sync && echo 3 | sudo tee /proc/sys/vm/drop_caches &&
  ./llama-bench -m <file> -p 4 -n 4 -r 1 -t 4` → **pp4 0.07 ± 0.00 t/s, tg4 0.07 ± 0.00 t/s**;
  8.63 GiB, 26.07 B params, 2.5 bpw, CPU (`libggml-cpu-ivybridge.so`), build `58bd04a05` (12925), exit 0 in 437 s.
  Log: `~/models-unloadable/caveling/bench-iq2_s.log`.
- `host:llama-bench b12925` — same binary, same flags, the 7.22 GiB UD-IQ1_S: pp4 0.15 / tg4 0.13 t/s.
  So 1.20x the bytes costs 0.47x the prompt speed and 0.54x the generation speed: the drop is steeper than
  the size, because 8.63 GiB exceeds this box's 7.84 GB RAM outright while 7.22 GiB still fit beside the desktop.
- verdict: 1 token per 14.3 s. Not interactive, not batch-usable, and no quant of this family fits — the
  smallest public Caveling (8.63 GiB) is over RAM, and the IQ1_S that does fit runs at 7.7 s/token.
- loop caveling-local-fit — falsifier was "installed llama.cpp gains `inkling2_loop` **and** a generation run
  beats 2 tok/s". The arch is now registered and the run is 0.07 t/s, so the falsifier does not fire: the
  `revert` decision now rests on a measurement of the quant that was actually in question, not on arithmetic.
