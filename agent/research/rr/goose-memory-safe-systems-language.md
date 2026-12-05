# goose-memory-safe-systems-language

status: done
date: 2026-12-02
method: seeds -> hops -> primary sources; every claim carries an id

Frame: does Goose buy anything on this host, and what would a Python tool have to look like for a
port to pay? The number that decides it is seconds per megabyte and peak RSS on our own data.

## Research
- `https://aardappel.github.io/goose/` — a memory-safe systems language with no heap allocator, GC or lifetime annotations; the compiler emits one C file, so it needs gcc/clang and not LLVM — the reason it can run on this Ivy Bridge (i7-3520M, no AVX2) at all.
- `https://api.github.com/repos/aardappel/goose` — 3995 stars, Apache-2.0, last push 2026-12-02, ~30k lines of C++, "produced almost entirely with AI" (Claude Fable) from Wouter van Oortmerssen's older design — a month-old language whose only implementation is the one AI wrote.
- `559ad7572df89fcd1273512d8679528bcdf876c252ec1f31608d3808b24125b3` — release v2026.4 linux-x64 (12,007,975 bytes) unpacked to `~/.local/opt/goose-v2026.4` (30 MB with docs, samples, tcclib); the archive's sha256 equals the digest GitHub publishes for that asset, and `goose version` prints `v2026.4 (runtime dce889723a23)`.
- `bin/pi-goose bench /tmp/goosetest/big.txt` — on 58,501,500 bytes of this tree's memory journal (8,213,000 words): Goose 0.28–0.29 s and 59.9 MB peak RSS; python3.14 doing the same re+Counter pass 2.99–3.05 s and 505 MB; `tr|sort|uniq` 8.2 s and 795 MB. 10.4x faster than Python here, 8.4x smaller.
- `gcc (GCC) 16.2.1 20260810` — `goose build` of the pinned program: 5.85 s for the first build (it compiles the C runtime once), 1.08 s warm, 88,440-byte binary; `goose toolchain` reports the compiler it will use.
- `samples/15_word_freq.goose:57` — the shipped sample aborts (`slice bounds out of range`, exit 1) on any input with fewer than 15 distinct words: reproduced 50/50 on an empty file and on a two-word file. Upstream's own tutorial-variant has an unguarded `rows[..15]`.
- `https://aardappel.github.io/goose/bench/results.html` — author's suite, 16 benchmarks, geometric mean 3.51–3.54x idiomatic C++, 1.24–1.26x hand-optimised C++, 1.12–1.19x best safe Rust. NOT reproduced here: GAPS.
- `https://aardappel.github.io/goose/docs/tutorial.html#18-limitations` — limits, from the same page: no function pointers, no escaping closures, no dynamic dispatch beyond ADT tags, whole-program compilation only, one resizable value per struct, arrays of variable-size elements not indexable.

## Tangential (2x)
- tangential: position-independent `from_bytes` verified deserialisation — from goose-memory-safe-systems-language — a structure that is written and read as its own bytes with a validation pass that rejects hostile input could replace the trust-JSON parsers in `bin/pi-workspace` state and `pi-claim` leases, which today accept whatever the file says.
- tangential: the 8x smaller working set (59.9 MB vs 505 MB for the same 58 MB input) — from goose-memory-safe-systems-language — this host has 7.7 GB and runs two sessions; `bin/pi-map`/`bin/mem` peak RSS is the thing that makes a second heavy job thrash, so a parse phase rewritten in Goose would be a percolation fix, not a speed one.
- tangential: whole-program-to-one-C-file — from goose-memory-safe-systems-language — a tool that must run where only a C compiler exists (a boot-time check, a recovery path before Python's venv exists) could be a Goose binary; `bin/pi-boot` is a candidate because it runs before the user session is whole.

## Systems impact
- `bin/pi-goose` — create — evidence `559ad7572df89fcd1273512d8679528bcdf876c252ec1f31608d3808b24125b3` — the adoption gate: locate, version, C compiler, build, and three assay runs whose counts are compared against an independent Python count; exit 3 when absent, 1 when it lies.
- `goose/wordfreq.goose` + `goose/README.md` — create — evidence `samples/15_word_freq.goose:57` — a pinned program that works on empty and tiny input, with the provenance and the two-line diff against the Apache-2.0 sample.
- `tests/pi-goose.sh` — create — evidence `bin/pi-tool check pi-goose` — pins the three ways the gate must fail (absent, wrong counts, failed build) and the determinism of its verdict line.
- `~/.local/opt/goose-v2026.4` — create — evidence `goose version` — 30 MB toolchain outside the agent tree, no LLVM, no AVX2 requirement, so it is not a percolation risk.
- `map.json` — change — evidence `bin/pi-map --check` — registers the new `goose` area so a new directory cannot land unmapped.
- nothing removed — evidence `bin/pi-research status` — remove-first found no row, timer or fallback whose deletion this evidence supports; the honest count of this run is one gate added and nothing deleted.

## Loops
- loop: toolchain-alive — metric: `bin/pi-goose check` verdict line (version, cc, binary size, and the three assay counts 0/0/0, 24/4/3, 84024/20004/8) — falsifier: any run whose summary disagrees with the independent Python count, or the pinned program failing to build, on the release shipped today — guard: `bin/pi-goose check` — probe: `bin/pi-goose check` — cadence: agenda row `goose-watch` (7d)

## Debate
- FOR: 10.4x the throughput of the Python that every tool in this tree is written in, on our own 58 MB journal, with 8.4x less memory, a C compiler as its only dependency and an 88 KB result — if any routine work here ever needs to be fast or small, this is the cheapest known way to get there, and the gate costs 4 s a week.
- AGAINST: the volume this host processes is a 585 KB journal and a 4 MB SQLite file; 3.0 s became 0.29 s on a weekly build that nobody waits for, so the win is unmeasurable in wall-clock the session never sees. The language is a month old, has one implementation written by an AI, no function pointers, whole-program-only compilation, and its own shipped sample crashes on an empty file — a port today buys a second toolchain to maintain for zero observable latency. A weaker FOR would have said "faster is better"; the AGAINST is the one with the number.
- decision: keep — because the measured crossover is not reached: no Python tool here runs long enough for 10x to be visible, so Goose is kept as a verified capability and a gate, with no port. The number that would flip it: a tool whose own run exceeds 2 s and is invoked more than 20 times a day (then 0.2 s x 20 pays for the 6 s build).

## Test
- red: `/tmp/goosetest/wf2` built from upstream's unmodified sample exits 1 with `goose runtime error: slice bounds out of range (samples/15_word_freq.goose:57)` on an empty file, 50 runs of 50 — green: `bin/pi-goose check` prints `goose v2026.4 cc=gcc bin=88440B empty=0/0/0 tiny=24/4/3 big=84024/20004/8 ok` and exits 0, and `tests/pi-goose.sh` shows the absent/wrong-count/failed-build paths exiting 3/1/1.
- tester: redteam — technique: hostile (empty and two-word inputs against the shipped sample), oracle (an independent Python word count of the same bytes, so a lying toolchain is caught), fault (a fake `goose` that builds a program printing invented counts, and one whose build fails)

## Implementation
- path: `bin/pi-goose` — check: `bin/pi-goose check` and `tests/pi-goose.sh` — status: done
- path: `goose/wordfreq.goose` — check: `bin/pi-goose check` — status: done
- task #691 — filed in this run, found by scaffolding: `bin/pi-tool new` writes `#!/usr/bin/env usr`
