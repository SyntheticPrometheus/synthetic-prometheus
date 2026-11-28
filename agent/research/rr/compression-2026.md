# Recent compression algorithms with innovative useful features

status: done
date: 2026-11-19
method: GitHub releases (openzl, lz4, clp, brotli, xz) plus arXiv 2610/2611, 6 min

## Research
- `meta/openzl` v0.3.0 2026-09-29 — PivCo Huffman LZ plus a Compression Transformer that selects/trains coders, dict bundles, instant-parse decode — 3,062 MB/s decode (2.73x) and +34.9% numeric ratio vs zstd -19 — asymmetric: slow encode, fast decode.
- `lz4/lz4` v1.11.0 2026-11-04 — random access inside frames (LZ4F_seek/LZ4F_tell, resumeFrame) plus 4 KB+64 KB dict speedup — 2,352 MB/s decode, +88% on 4 KB blocks — seek is the feature, not the ratio.
- `arXiv:2610.37176v2` 2026-10-27 — permutation-based compression of the HNSW graph with SIMD Stream VByte at query time — up to 52.7% ratio, negligible latency — the graph index we keep in memory verbatim.
- `arXiv:2611.05871v1` 2026-11-04 — batch-invariant arithmetic coding parallelises the sequential token dependency on GPU — 5.8x encode, 3.0x decode — a GPU win with no meaning on this CPU.
- `y-scope/clp` v0.14.1 2026-10-27 — clp-json searches compressed JSON logs without full decompression — ratio/throughput not stated in the release — the interesting property is search without inflate.
- `google/brotli` v1.2.1 2026-10-21 and `xz` v5.8.4 2026-09-09 — security-only releases (CVE-2026-111497, GHSA-5qpq-xqfv-j9pg) after a 7-month patch lag — a decoder is an attack surface, so ratio is not the only axis.

## Tangential (2x)
- tangential: KV-cache and weight compression (GAAC, LittleBit, Bonsai 2) — from compression-2026 — it could move a 7B model's residency under 7.7 GB without changing the kernels, which is the local-independence question.
- tangential: ALP/adaptive float compression with SIMD FastLanes — from compression-2026 — it applies directly to the float embeddings stored beside memory.db, which no lossless text codec handles well.

## Systems impact
- bin/pi-burn reporting path — create — evidence `meta/openzl` v0.3.0 — a measured row for bytes-on-disk per subsystem (journals, memory.db, research caches) so a codec change is chosen on our bytes.
- research cache and session journal rotation — change — evidence `lz4/lz4` v1.11.0 — random access means a compressed log can be read without inflating the whole file, so retention can lengthen without a latency tax.
- brotli/xz decoders on untrusted input — remove — evidence `google/brotli` v1.2.1 — do not decompress fetched web payloads in-process; the CVE history is the argument, and pi-web already fetches text.

## Loops
- loop: corpus-compression — metric: bytes on disk and milliseconds to grep one month of journals — falsifier: a codec that saves 20% disk and doubles read latency — guard: tests/pi-research.sh plus a timed command in the digest — probe: none — cadence is "none until measured": no measurement exists yet — cadence: none until measured
- loop: decoder-surface — metric: number of C decoders reachable from fetched input — falsifier: a fetched payload that reaches a decoder with no sandbox — guard: pi-preflight secrets/web — probe: none — no command enumerates decoders reachable from fetched input — cadence: each publish

## Debate
- FOR: OpenZL's 3,062 MB/s decode at +34.9% ratio would pay for itself on a 2-core Ivy Bridge, where decode speed is the whole cost / AGAINST: the release notes give no pre-AVX2 number, the Transformer tier trades CPU for ratio, and our corpus is a few hundred MB — not 1 GB of enwik
- decision: keep — because the measurement that decides is ours, and it is a task, not a package install

## Measured on our bytes (2026-11-22, this host, single-threaded CLI)

method: `research/rr/compression-bench/bench.sh` (copies the corpus to /tmp, never edits it); random access by `raseek.c` — lz4 in independent 256 KiB blocks + index, zstd as one frame, 200 random 4 KiB windows.

corpus (`du -sb`): sessions 293,135,448 B / 356 `.jsonl` (median 264 KB, max 86 MB — the big one is why per-file frames are not enough); memory/journal 385,001 B; memory.db 3,375,104 B; research caches 12,948,586 B (.litwalk 12.4 MB + .arxiv 0.6 MB). Ratio / compress / decode, MB/s:

| corpus | bytes | zstd -3 | zstd -19 | lz4 -1 | lz4 -12 |
|---|---|---|---|---|---|
| journal | 385 KB | 2.77x 39/95 | 3.10x 1.7/137 | 1.78x 150/207 | 2.37x 17/161 |
| memory.db | 3.4 MB | 2.35x 59/229 | 2.61x 2.6/198 | 1.69x 234/410 | 1.95x 11/407 |
| research | 12.9 MB | 6.33x 110/411 | 9.90x 1.6/400 | 3.38x 437/546 | 4.70x 19/559 |
| sessions (64 MB) | 64 MB | 3.59x 138/675 | 4.25x 1.5/265 | 2.13x 576/997 | 2.56x 32/1111 |

Random access — cost to read one 4 KiB window, and the share of the file a codec had to inflate for it:

| corpus | lz4 block seek | zstd -3 mean byte | amplification lz4 / zstd |
|---|---|---|---|
| journal | 0.12 ms | 0.54 ms | 56% / 50% |
| memory.db | 0.066 ms | 2.89 ms | 60% / 50% |
| research | 0.091 ms | 12.75 ms | 30% / 50% |
| sessions 64 MB | 0.093 ms | 75.80 ms | 48% / 50% |

findings that change the README's story:
- `LZ4F_seek()`/`LZ4F_tell()` are in `lz4file.h` (file-handle layer, experimental section), not `lz4frame.h`; the block primitive is `LZ4F_resumeFrame()`. Arch's lz4 1.11.1 headers expose neither `seek` nor `resumeFrame`, and upstream `dev` still has no seek in `lz4frame.h` — so "LZ4F_seek" is a file API, and a frame-level seek in lz4 means building a block index (what `raseek.c` does).
- zstd has no seek in the CLI; its seekable format is `contrib/` only, so any random byte costs decode-from-frame-start. That is 815x the lz4 block seek on the 64 MB session stream, and 140x on the 12.9 MB research cache.
- zstd -19 on session text is 1.5 MB/s (45.1 s per 64 MB) for 4.25x vs 3.59x — 93x the CPU for +18% ratio. Rejected for journals.
- nothing we own is compressed today: zero `.zst`/`.lz4` outside Python venvs, and disk is 50 GB used / 298 GB (17%). There is no ratio pressure to buy.
- decode is fast everywhere on this CPU (lz4 1 GB/s, zstd -3 675 MB/s on sessions), so codec CPU is not the constraint; bytes read per lookup is.

## Test
- red: no recorded bytes-per-subsystem figure exists, so any codec claim is unfalsifiable — green: du -sb on journals, memory.db and research caches piped into one table — output: measured 2026-11-22, tables above, reproducible via `research/rr/compression-bench/bench.sh`
- tester: tester — technique: fault

## Implementation
- path: skills/research-to-ship/SKILL.md — check: bin/pi-research check --done — status: done
- path: research/rr/compression-2026.md — check: bin/pi-research check --done — status: done
- task #262 — measure zstd vs lz4 seek vs OpenZL on our own bytes before changing a path — status: done for zstd/lz4 (all four corpora, tables below); OpenZL v0.3.0 NOT measured — its CLI target pulls a vendored xgboost build (ML selector trainer) and the library-only build was still compiling at cutoff, so there is no OpenZL number on our bytes

## Decision (2026-11-22)
- change no path now: 248 GB free, and the corpus decodes at 0.7-1 GB/s, so compression would buy disk we do not need and add a decoder plus an index to every read.
- if a path must change, the measured order is: lz4 -1 + 256 KiB block index for append-only journals we grep (0.09 ms/lookup on 64 MB vs 76 ms for zstd, at 48% read amplification); zstd -3 for cold, whole-file caches (6.33x at 411 MB/s decode on research); never zstd -19 on session text.
- falsifier: sessions grow past 20 GB, or a grep across a month of journals exceeds 2 s wall — then rerun `bench.sh` and revisit. Until one of those numbers is true, the interesting column (ms per lookup) is already answered and the codec is not the problem.
