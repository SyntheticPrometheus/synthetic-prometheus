# llm-wiki-compiled-memory

status: done
date: 2026-12-21
method: seeds -> hops -> primary sources; every claim carries an id
topic: Karpathy's LLM-wiki pattern (2026-04-04) against this host's memory store

## Research
- `GIST:442A6BF5` Karpathy, "LLM Wiki — example of an idea file", gist created 2026-04-04 16:25Z, 5,000+ stars in 8 months — argues the failure of RAG is that nothing accumulates: the model re-finds and re-pieces five documents on every question, while a compiled wiki has the cross-references already resolved and the contradictions already flagged — bears on `bin/mem`, which is Raw-RAG by design (raw text never rewritten, indexes additive).
- `BLOG:SEQUOIA-ASCENT-2026` Karpathy, "Sequoia Ascent 2026 summary", 2026-04-30 — names the LLM-wiki as "the clearest example" of Software 3.0, i.e. an information transformation that was not programmable before; 1 of 6 numbered sections in the talk, so this is his own ranking, not a reader's.
- `HN:2026-04-25-WUPHF` Show HN "A Karpathy-style LLM wiki your agents maintain (Markdown and Git)", 260 points — the shipped shape of the pattern: markdown+git as source of truth, BM25+SQLite index on top, no vector or graph db — bears on us because `mem` is the inverse (index+db first, no browsable pages).
- `LOCAL:MEM-DB-2026-12-21` measured on this host: `mem` holds 51 live `kind='digest'` rows (extractive theme indexes written by `consolidate --digest`), 212 decisions, 248 lessons, 55 sources — so the *compiled* layer the gist asks for already exists here; what was missing is the view a human or a session browses.
- `LOCAL:GIST-READ` measured: the gist's own value proposition is "the wiki is a persistent, compounding artifact" — one page, 81,424 chars rendered, no numbers in it; the pattern is prose, so any adoption claim has to be measured here, not quoted from it.

## Tangential (2x)
- tangential: RAG vs compile tradeoff at write time — from llm-wiki-compiled-memory — could shrink `mem brief` by removing the re-synthesis a session does from 8 raw rows every start (brief budget 1100 tok, ~987 used).
- tangential: `consolidate --digest` cadence (`memory-consolidate` agenda row, 1w) — from llm-wiki-compiled-memory — if the wiki view is rendered from digests, the row is the freshness clock and a stale page count is measurable, not prose.
- tangential: dangling references as a stale-page detector — from llm-wiki-compiled-memory — the one thing a search index cannot report (an indexed chunk that no longer exists) a projection can, which turns "wiki rot" into an exit code.
- tangential: graph view / `pi-mem-view` — from llm-wiki-compiled-memory — Obsidian's graph view is the gist's IDE; we have `pi-mem-view` and `edges`, so a page-to-page link set is the missing piece, not a new store.

## Systems impact
- `bin/mem.py` — change — evidence `LOCAL:MEM-DB-2026-12-21` — adds `wiki [--out DIR] [--check]`, a read-only projection of the 51 digest rows into `memory/wiki/`, with each `#N` ref resolved to its title; no DB write, no schema change, raw rows untouched (Raw-RAG holds); `consolidate --digest` stays the writer (the separator wuphf makes), so the wiki is only a reader.
- `memory/wiki/` — create — evidence `GIST:442A6BF5` — 52 files (51 pages + index), regenerable, the browsable half `mem` never had.
- `tests/mem-wiki.sh` — create — evidence `LOCAL:GIST-READ` — pins page count, determinism (two runs diff clean) and the guard (a phantom ref must be exit 3).

## Loops
- loop: wiki-rot — metric: dangling refs (`bin/mem wiki --check` exit code and its printed count; 242 refs / 0 dangling at first run) — falsifier: a page whose source row is gone and `--check` exits 0 — guard: `tests/mem-wiki.sh` (inserts a phantom digest and requires exit 3) — probe: `bin/mem wiki --check` | none — cadence: none (the `memory-consolidate` 1w row regenerates; add a `wiki --check` line to it)
- loop: page count vs digest count — metric: `memory/wiki/*.md` minus index == live digest rows — falsifier: a digest added and pages not rising — guard: `tests/mem-wiki.sh` first assertion — probe: none — a page count is already pinned by the test's first assertion, so a second instrument would measure the same bytes — cadence: none

## Debate
- FOR: the compiled artifact already exists here (51 digests) and cost nothing to project; resolving 242 refs into titles turns an index nobody opens into 52 browsable pages, and a dangling-ref exit code is a stale-claim detector that BM25 cannot produce. Cost: ~55 lines, one test.
- AGAINST: a wiki nobody browses is a second copy of data that already has two (DB, journal); the gist's own workflow needs a human in Obsidian, and this host's reader is a session with `mem search` at ~12 ms — the projection may be decoration, and 52 files in git is 52 files to keep from drifting (`pi-docs-drift` does not read `memory/`).
- decision: keep — because the measurement, not the pattern, decided it: `--check` on first run found 1 dangling ref in 248, and it was a false positive (`(task #873)` read as a memory id) — a bug in the projection that would have been invisible had the pages not been rendered. The renderer had to be taught the difference; 0 dangling after the fix. That is the payoff the AGAINST side could not price: the first run of a projection is a lint over the compiled layer.

## Test
- red: `bin/mem wiki --check` exited 3 with `dangling: #873` (a task id, not a memory) — green: `bin/mem wiki --check` -> `wiki: 51 page(s), 242 ref(s), 0 dangling`, rc 0 — output: `rc=0`
- red: no `wiki` subcommand existed — green: `bin/mem --help` lists `wiki`, `memory/wiki/` holds 52 files — output: `wiki: 51 page(s), 242 ref(s), 0 dangling -> $HOME/.pi/agent/memory/wiki`
- red: guard could pass quietly — green: `tests/mem-wiki.sh` inserts `Theme: phantom` citing `#999999` and requires rc 3 — output: `ok mem-wiki: 52 pages (51 digests + index), deterministic, phantom ref -> 3`
- tester: shell — technique: oracle — page count recomputed from `sqlite3` rather than trusted from the tool's own stdout; two runs diffed byte-for-byte

## Implementation
- path: `bin/mem.py` (`cmd_wiki`), `tests/mem-wiki.sh`, `memory/wiki/` — check: `tests/mem-wiki.sh` — status: done
