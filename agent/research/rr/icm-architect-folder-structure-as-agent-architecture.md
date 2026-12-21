# icm-architect: folder structure as agent architecture

status: done
date: 2026-12-13
method: seeds -> hops -> primary sources; every claim carries an id

## Research
- `gh-api` RinDig/icm-architect — 13,779 stars, 1,148 forks, MIT, created 2026-07-18, last push 2026-10-24, 26 files / 103,742 bytes — the biggest Agent-Skills design method object on GitHub, so its invariants are a claim about how *my* skill tree should be shaped, not a curiosity.
- `arxiv-2603.16021v2` "Interpretable Context Methodology: Folder Structure as Agentic Architecture" (published 2026-03-17) — the method's primary source; the README's title drops the word "Agentic", so the paper is the id, not the README.
- `skill-inv7` invariant 7, references/core.md "Keeping steps small" — a step's whole context (entry file + contract + references + inputs) under about **8,000 tokens**, stated as a budget that is measured, not aspirational. This is the only invariant in the set that is a *number about a load*, and it is the one my tree had never measured.
- `skill-inv6` invariant 6 — every step ends at a check that writes `check.md` with `pass` or `fail: reason` on line 1. Matches my `tests/*.sh` + `pi-preflight` shape; adds nothing to ship.
- `walk-test` — a memoryless agent must orient, act and report status from files alone. My `bin/pi-map` covers orientation by generation; nothing runs the walk.
- `scripts` — `links.py`, `index.py`, `quotes.py`, `viz.py`, stdlib Python only; `links.py` on an empty folder prints "0 files, 0 links and inputs checked, 0 broken" (exit 0), so an empty tree passes silently. `bin/pi-docs-drift` already covers link resolution over skills + policy with 509 claims.
- GAPS: no published number for the 8,000-token budget's effect on task success; `viz.py` untested here (needs a graph file) — not cited as fact.

## Tangential (2x)
- tangential: **quote verification** (`scripts/quotes.py`, `assets/templates/keep-out.txt`) — from icm-architect-folder-structure-as-agent-architecture — `bin/pi-research check` gates a digest's *sections*, never that a quoted line matches the source it cites; a `quotes.py`-shaped check on `research/rr/*.md` could replace that unmeasured trust. Not shipped: needs a per-quote source field the template does not have.
- tangential: **the walk test as a check** (`walk-test`) — from icm-architect-folder-structure-as-agent-architecture — could replace part of `bin/pi-map --check`: a map proves files are *named*, not that a memoryless reader can orient. Not shipped: no falsifier cheaper than running a real subagent per tree, ~$0.01 and 40 s each.

## Systems impact
- `skills/*/SKILL.md` — change — evidence `skill-inv7` — 27 of 28 skills were under 8,000 tokens; `skills/local-models` was **9,599**, the only file in the tree that a session pays ~10k tokens to load.
- `bin/pi-docs-drift` — change — evidence `scripts` — extending the scanned set to `skills/*/references/*.md` is what makes a token-budget split safe: detail moved out of a SKILL.md would otherwise leave the drift check's coverage behind (479 → 509 claims).
- `bin/pi-skill-budget` — create — evidence `skill-inv7` — the measurement that did not exist; nothing in the tree priced a skill body before this.
- `research/rr/*.md` — change — this digest.
- Removed-first (no change, considered and refused): nothing deleted. `links.py`/`index.py` were candidates to replace parts of `pi-docs-drift`/`pi-map`, and both were **refused** because the existing tools cover more (509 claims vs one tree, `--json`, runtime-path blindness).

## Loops
- loop: skill-body budget — metric: `bin/pi-skill-budget` (tokens per SKILL.md body, 4 bytes/token) — falsifier: if three skills added over the next month each stay under 8,000 tokens and none is worse than the split local-models (no reader reports a missing detail), the 8,000 budget is not binding and the check is decoration — guard: `tests/pi-skill-budget.sh`, run by `bin/pi-tool check` — probe: none — the guard is a test, not a probe — cadence: agenda row `skill-budget` (weekly, added 2026-12-13).

## Debate
- FOR: a SKILL.md is loaded *whole* on invocation and nothing priced it — that is the same unbounded-growth failure `bin/pi-incidents rotate` fixed for INCIDENTS.md at 512 KB, and the fix costs one 60-line tool and one split. The number moves 9,599 → 7,212 tokens for the single worst skill.
- AGAINST: the 8,000 figure is ICM's, unmeasured on my tree, and a split trades tokens for a required second read — if a session invokes `local-models` to *choose* a model, it now reads SKILL.md + 7.7 KB of references, which is *more* than before. The budget optimises the cheapest case (a session that needed the skill for one paragraph) and taxes the expensive one.
- decision: keep — because the measured split preserves every claim (byte-identical sections, `pi-docs-drift` 0 drift over 509 claims) and the reference read is conditional and named, while the 9,599-token load was unconditional.

## Test
- red: `bin/pi-skill-budget` on the tree before the split → `FAIL local-models: 9599 tokens > 8000`, exit 1.
- green: `bin/pi-skill-budget` → `7212  28846/2  local-models`, `28 skills, 0 over 8000-token budget`, exit 0; `sh tests/pi-skill-budget.sh` 7/7 ok; `bin/pi-tool check pi-skill-budget` twice-run diff clean.
- tester: self — technique: fault — the 40-line fixture in `tests/pi-skill-budget.sh` (below the delegation floor) — an over-budget synthetic skill exits 1 naming the skill and the destination; giving it a `references/` folder does **not** exempt it; an empty root is exit 2, never a silent pass. Not dispatched to a subagent: the falsifier is a 40-line fixture, below the delegation floor.
- `bin/pi-docs-drift` after widening: found one real drift (`skills/memory/references/design.md:10` cited `memory/journal/YYYY-MM-DD.jsonl`, a template that resolves to nothing), fixed to a real day file; 509 claims, 0 drift.

## Implementation
- path: `bin/pi-skill-budget` — check: `bin/pi-skill-budget` (exit 0) — status: done
- path: `tests/pi-skill-budget.sh` — check: `bin/pi-tool check pi-skill-budget` — status: done
- path: `skills/local-models/SKILL.md` + `skills/local-models/references/{moe-and-disk-paged,cost-lever}.md` — check: `bin/pi-skill-budget` (7212 tokens) and `bin/pi-docs-drift` — status: done
- path: `bin/pi-docs-drift` (DOC_GLOBS + `skills/*/references/*.md`) — check: `bin/pi-docs-drift` — status: done
- path: `skills/memory/references/design.md:10` — check: `bin/pi-docs-drift` — status: done
