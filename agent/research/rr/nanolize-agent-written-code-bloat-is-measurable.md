# nanolize: agent-written code bloat is measurable

status: done
date: 2026-12-20
method: seeds -> hops -> primary sources; every claim carries an id

## Research
- `GH-repo` NVlabs/nanolize — created 2026-12-04T16:03Z, last push 2026-12-20T04:50Z, 1525 stars,
  91 forks, Apache-2.0, Python, topics `ai-agents claude-code codex coding-agents llm mcp
  token-efficiency`, tech report arXiv 2612.10354. A *repo shrinker plus a coding skill*, not a model.
- `GH-readme` two products — `nano-skill/nano-coding` is an always-on skill (4552 bytes) of lean-code
  rules; `nanolize` is a CLI/plugin that rewrites an existing repo keeping the behaviours you select.
  Claims: 45.3% fewer tokens over 9 full-repo Python benchmarks, 58.8% fewer source tokens over 14
  multi-language repos, **1318/1318 frozen behaviour checks passing**; Code2Video 51.4% smaller code,
  68.7% fewer session tokens, 53.2% lower cost.
- `GH-ext` the repo ships a pi extension (`.pi/extensions/nanolize.ts`, 114 lines) — so this harness is
  a first-class target: it registers the nanolize stdio MCP server with `exposure: "direct"` and
  injects a `<NANOLIZE_PI_HARNESS>` block on every message. First-hop finding: `direct` exposure is
  exactly what `bin/pi-preflight`'s tool-schema check refuses (task #263 took the first request from
  18,928 chars to 5,279 by deferring four servers), and the inject costs prompt tokens on a harness
  whose local rail budget is a measured 1,409-token prompt (`bin/pi-local-ctx`).
- `GH-tests` the shrinker's own tree is not nano: `tests/test_scope_check.py` 169 KB,
  `tests/test_vitest_design.py` 145 KB, `tests/test_understanding.py` 139 KB. The claim is about what it
  *emits*, not what it *is* — the instrument is allowed to be fat.
- `LOCAL-size` what code costs here, measured today: `bin/` 8,135,969 chars over 112 files (~2.03 M
  tokens), `skills/*/SKILL.md` 236,725 bytes over 28 skills (~59 k tokens).
- `LOCAL-tokaudit` `bin/pi-tok-audit` over 273 session files: 6.88 M stored tokens, of which
  toolResult 3.60 M = **52.3%**, thinking 29.2%. Code an agent reads is the biggest single bucket —
  which is the only reason repo size is a bill here rather than an aesthetic.
- `LOCAL-weight` new instrument, `bin/pi-code-weight bin skills`: **509,460 tokens** over 170 files
  after dropping comments, docstrings and blank lines (chars/4, same arithmetic as pi-tok-audit).

## Tangential (2x)
- tangential: write-efficiency of the harness prompt itself (AGENTS.md 30,648 bytes always loaded) — from
  nanolize: nanolize-agent-written-code-bloat-is-measurable — could shrink the one file every session
  pays for; metric is the first-request prompt size, already measured by pi-local-ctx.
- tangential: `pi-tok-audit --cap` versus real repo shrink — from nanolize: same file — decodes whether
  toolResult volume is dominated by log noise (cappable, free) or by source reads (shrinkable only by
  editing code). If the cap removes most of it, nanolize is the wrong lever.
- tangential: capability inventory as the equivalence oracle (`docs/examples/capability_project`,
  `capabilities.json`) — from nanolize: the rewrite is verified per *capability*, not per test file, so a
  behaviour no test names is sold as preserved. This host has 113 tools and per-tool tests; a
  capability index would name what a test suite silently omits.
- tangential: the `direct` MCP exposure in their pi extension — from nanolize: would flip
  `pi-preflight tool-schema` and raise first-request tokens; adopting means vendoring with `deferred`.
- tangential: code graph index (`colbymchenry/codegraph`, a stated dependency) — from nanolize: overlaps
  `bin/pi-repomap`/`pi-map`; adopting it would be a second index of the same tree and would need
  `pi-map --check` to agree.
- tangential: token-efficiency as a scoring axis for agent benchmarks (`token-efficiency` topic) — from
  nanolize: could replace a line-count baseline in `bin/pi-review` with a weight baseline.

## Systems impact
- `bin/pi-code-weight` — create — evidence `LOCAL-weight`, `LOCAL-tokaudit` — a number for code-as-context
  plus a ratchet mode (`--check BASELINE`), so any future shrink claim is checkable instead of felt.
- `tests/pi-code-weight.sh` — create — evidence `LOCAL-weight` — pins the three promises: comments free,
  same tree same number, growth fails while removal does not.
- `bin/pi-map`, `MAP.md` — change — evidence `GH-repo` — a new tool must be indexed (`pi-map --check`).
- `~/.pi/agent/vendor/` (not taken) — remove-first: nanolize's pi extension would inject per-message
  prompt text and register a `direct` MCP server; cost is paid on every rail including the free one, and
  the benefit (a rewrite of my own harness) is the riskiest edit in the tree. Rejected, recorded here.
- `bin/pi-tok-audit --cap` — change — evidence `LOCAL-tokaudit` — the cheaper lever if the cap removes
  most toolResult volume; must be measured before any repo rewrite is attempted.

## Loops
- loop: code-weight — metric: `bin/pi-code-weight bin skills | tail -1` = 509,460 tokens today — falsifier: total stays <= 509,460 across two months while new capabilities land, which would mean bloat is not accumulating — guard: `sh tests/pi-code-weight.sh` — probe: none, a report carries no pass/fail claim — cadence: none (a row needs a per-directory baseline and the tree carried 10 foreign uncommitted paths today)
- loop: cap-vs-shrink — metric: `bin/pi-tok-audit --cap 8000` — falsifier: cap removes <25% of toolResult volume, so the volume is source reads — guard: `bin/pi-tok-audit` itself exits non-zero on an unreadable journal, so the guard is the tool — probe: none, the number is a counter not a claim — cadence: audit row. MEASURED 2026-12-20: cap saves 1.36 M of 14.43 M chars = 9.5% (0.34 M tokens), so the falsifier fired: the cap is not the lever, code size is
- loop: capability-oracle — metric: `bin/pi-tool pins` unpinned count — falsifier: zero tools named by no test, so a rewrite could trust the suite — guard: `bin/pi-tool pins` — probe: none, a count has no falsified state — cadence: none

## Debate
- FOR: toolResult is 52.3% of 6.88 M stored tokens and `bin/` alone is ~2.03 M tokens of source; a
  measured 45-59% cut on the files agents actually read is the largest single context saving available,
  and the repo ships a pi extension plus agent-specific runner adapters, so the tooling cost of trying it
  is one install (`uv tool install git+…`) and one sandboxed run.
- AGAINST: the payoff is per-file, not per-tree — a session reads a handful of files, so 50% off a 2 M-token
  tree is real but small per turn, while the risk lands on 113 operational tools whose behaviour is pinned
  by their own shell tests and whose tree currently carries other sessions' uncommitted work; and the
  repo's own equivalence oracle is a capability inventory (`capabilities.json`) that this host does not
  have, so "1318/1318 checks pass" would not transfer — a passing suite is not a passing capability set.
- measured after the debate: `pi-tok-audit --cap 8000` removes only 9.5% of toolResult volume (1.36 M of 14.43 M chars), so log truncation cannot reach the bucket and code size is the remaining lever — the missing number is per-session file-read tokens, not the lever's existence; a task measures that before any install.
- decision: revert the adoption (no install, no vendored extension), keep the instrument — because the
  measured saving per session is unproven (0 sessions of data) while the measured cost of being wrong on a
  live harness is 113 tools; the number that decided it is 52.3% toolResult share against 0 measured
  per-session file-read tokens.

## Test
- red: `bin/pi-code-weight bin skills` did not exist (command not found) — the 509,460-token figure had no
  command behind it.
- green: `sh tests/pi-code-weight.sh` prints 6 `ok` lines and `PASS pi-code-weight`;
  `bin/pi-tool check pi-code-weight` → `ok pi-code-weight` (run twice, identical).
- first run was a false green in the making: `set -eu` aborted the script at the first expected-failure
  assertion, so "grown file fails" never ran and the script exited 1 silently — caught by reading the
  output rather than the exit code; fixed with an `rc()` helper that captures the status.
- tester: self — technique: boundary (exit codes, empty/comment-only file, removed path)

## Implementation
- path: `bin/pi-code-weight` — check: `bin/pi-code-weight bin skills` → `509460 tok total over 170 files` — status: done
- path: `tests/pi-code-weight.sh` — check: `sh tests/pi-code-weight.sh` → PASS — status: done
