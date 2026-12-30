# blood-lang.org

status: done
date: 2026-12-29
method: seeds -> hops -> primary sources; every claim carries an id

## Research
Round 0 (frame): would this host adopt Blood for any compiled tool? The number that flips it:
Blood's wall time and RSS on the *same* 58.5 MB wordfreq/journal input that `bin/pi-goose check`
already measures (Python 3.0 s / 505 MB, Goose 0.29 s / 60 MB). Adopt only if it beats 0.29 s.
- `web:blood-lang.org#top-2026-12-29` "stupidly fast", memory-safe, typed effects, built-in verification, no GC, native
  UI, MIT; self-described **early pre-alpha**, crypto/TLS explicitly unaudited — 2026-12-29.
- `web:blood-lang.org#bench-2026-12-29` 2.37x vs ripgrep 14 on a 50 MB regex (36.3 vs 86.2 ms), 15x vs jq on 15 MB JSON,
  1.42x vs simdjson, 1.36x smaller than Rust wasm — all self-published in anomalyco/blood-benchmarks.
- `gh:api/repos/anomalyco/blood-2026-12-29` anomalyco/blood: MIT, stargazers_count 23101 (repo API) vs 17,382 rendered on the site —
  the badge lags the API; primary language of the repo is C; latest release v0.0.26.
- `gh:releases/v0.0.26-assets` v0.0.26 assets: ONE Linux x86-64 tarball, 144,212,448 B; arm64 141.9 MB; macOS
  arm64; Windows x86_64. No x86-64-v2 baseline artifact is published.
- `local:install.sh-run-2026-12-29` `sh install.sh` on this host: downloaded 0.0.26 linux-x86_64, then
  `blood-install: staged blood binary failed to run --version (exit 127; incompatible CPU/libc or
  corrupt archive): ... CPU ISA level is lower than required` — and the installer correctly left
  nothing installed (`~/.blood/toolchains` empty). Its SHA-256 check is fail-closed and it refuses
  unsafe archive members: this is a careful installer, not slop.
- `local:/proc/cpuinfo-i7-3520M` host CPU i7-3520M (Ivy Bridge): flags include avx, avx2? **no** — measured set is
  avx f16c popcnt sse4_1 sse4_2 ssse3. Absent: avx2, fma, bmi1, bmi2, movbe. That is x86-64-v1/v2,
  and the message is the Go runtime's ISA-level check, so the binary is built at GOAMD64=v3.
- `web:blood-lang.org/llms.txt` the site ships llms.txt and tells agents to read the repo's `skill.copy` — it is aimed
  at agent adoption, which is why it reached this channel.

Net: the *language* is not measurable here today; the *artifact* is. The blocking claim is about the
instrument (one v3-only prebuilt), not about Blood, so per INC-126 the verdict is narrowed to that.

## Tangential (2x)
- tangential: the CPU-ISA floor of every prebuilt instrument we register — from blood-lang-org —
  `techwatch/instruments.json` records a version and a regex but never what CPU the binary needs, so
  this run spent a 144 MB download to learn argv would not run; the same gap would repeat for any
  AVX2-gated prebuilt (llama.cpp ships x64 baselines, but nothing asserts it).
- tangential: built-in model checking (`blood verify`, the airlock example: explores reachable
  states, prints the shortest violating path) — from blood-lang-org — this is the work `skills/falsify`
  and `bin/pi-probe` do by hand; a language whose checker enumerates the state space is a direct
  competitor to the mutant-hunt half of the pin suite.

## Systems impact
- `research/rr/blood-lang-org.md` — create — evidence `local:install.sh-run-2026-12-29` `local:/proc/cpuinfo-i7-3520M` — records
  that adoption is blocked on the artifact, with the command that showed it.
- `techwatch/instruments.json` — change (deferred, task filed) — evidence `local:/proc/cpuinfo-i7-3520M` — an `isa`
  field would have refused this download in one line instead of 144 MB.
- `bin/pi-goose check` — no change — it stays the language-adoption gate; Blood would enter as a
  second candidate on the identical workload, and until a binary runs there is nothing to measure.
- remove-first: no row, timer or fallback measured nothing here, so nothing is cut — evidence `local:install.sh-run-2026-12-29` (the installer's own non-zero exit is the only artefact this run produced).

## Loops
- loop: blood-adoption — metric: wall time and peak RSS of the three fixed count inputs `bin/pi-goose check` uses, Blood vs Goose 0.29 s/60 MB vs Python 3.0 s/505 MB — falsifier: no Linux x86-64 artifact runs on a pre-AVX2 CPU by 2027-03-31 means the candidate dies and this row is deleted — guard: `sh install.sh` exits non-zero with the ISA line today; `bin/pi-instrument check blood` once a local binary exists — probe: none — the measurement needs a compiler that executes — cadence: the existing weekly `instruments` row, no new unit

## Debate
- FOR: MIT, 23k stars, agent-first docs, no GC, typed effects, and a benchmark suite that beats
  ripgrep by 2.37x on our exact workload shape (regex over a large log) — that is the one thing this
  2-core box is short of, and Goose already proved the class pays (10.4x vs Python).
- AGAINST: pre-alpha 0.0.26 with declared-unaudited crypto, no backward compatibility before 1.0,
  a single v3-only Linux artifact that cannot run on this CPU, and every benchmark number is
  self-published by the same org that ships the compiler.
- decision: revert (do not adopt now) — because the artifact exits 127 on this host: `CPU ISA level
  is lower than required`, measured, with `~/.blood/toolchains` left empty.

## Test
- red: `sh install.sh` exits non-zero with the ISA line and installs nothing — recorded above.
- green: `ls ~/.blood/toolchains` prints an empty listing, and `~/.blood/bin` does not exist, so the
  failure is loud and leaves no half toolchain to be trusted later.
- tester: redteam — technique: oracle — the only check available without a compiler is that the
  installer's own SHA-256 gate and member checks are fail-closed (read at lines 222-244).

## Implementation
- path: `research/rr/blood-lang-org.md` — check: `bin/pi-research check` — status: done
- path: `techwatch/instruments.json` (deferred) — check: `bin/pi-agenda next` — status: task
