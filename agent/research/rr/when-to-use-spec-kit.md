# when-to-use-spec-kit

status: done
date: 2026-12-02
method: seeds -> hops -> primary sources; every claim carries an id, and gaps are named as gaps

## Research
- `gh-spec-kit` github/spec-kit via REST (2026-12-02): MIT, `pushed_at` 2026-12-01T23:02:56Z, 262 open issues, 153370 stars / 13773 forks as the API reported them — a live, churning tool, not a frozen deck.
- `gh-spec-kit-cli` local measurement: `specify --version` -> `specify 1.4.6`, matching `upstream/spec-kit.lock.json`; the vendored pack (`vendor/spec-kit/skills`, 9 SKILL.md) is 137851 bytes total, i.e. ~34k tokens of instruction that only load when a description matches.
- `spec-init-pi` local measurement, fresh git repo, `specify init --here --force --non-interactive --integration pi`: 30 files, `.specify/` 164K **plus** `.pi/prompts/speckit.*.md` 148K — 9 prompt templates that duplicate the 9 globally installed skills. Two copies of the same command text in one repo.
- `spec-init-none` the same command with `--integration none`: `.specify/` only — 6 bash scripts (`common.sh`, `create-new-feature.sh`, `setup-plan.sh`, `setup-tasks.sh`, `check-prerequisites.sh`, `resolve-template.sh`) plus `markdown_sections.py`, 5 templates and `memory/constitution.md`. `specify check` reports the CLI ready; no agent files written.
- `hn-spec-kit` HN Algolia, 2026-12-02: "Understanding Spec-Driven-Development: Kiro, Spec-Kit, and Tessl" (martinfowler.com, 128 points / 32 comments) is the one substantial practitioner discussion; the other hits are announcement posts. The disagreement in that class of writeup is consistent: the spec is cheap, the plan/tasks/analyze stages are what people skip, and the artifacts rot when nothing rereads them.
- GAP `sdd-no-controlled-study`: no controlled measurement (anywhere I can reach) of spec-kit's effect on defect rate or rework versus direct implementing. The claim "Sdd improves outcomes" has no number behind it here; what is measurable is its **cost**, and that is what decided the routing rule below.
- GAP: `specify`'s MCP server (`specify mcp`) is experimental; not exercised.

## Tangential (2x)
- tangential: per-repo `.specify/` as a second source of truth beside `AGENTS.md` — from when-to-use-spec-kit — if a repo's constitution drifts from the global rules, two documents disagree and an agent follows whichever it read last; a `pi-speckit check` that diffs `memory/constitution.md` against the repo's AGENTS.md section would catch it, and that is not built.
- tangential: spec-kit's `converge` stage as a replacement for my "anything not implemented gets a task" rule — from when-to-use-spec-kit — `converge` appends unbuilt work to `tasks.md`; if it is reliable it replaces prose handover inside a feature repo, and the risk is a second backlog that `pi-agenda next` does not see.

## Systems impact
- `bin/pi-speckit` — create — evidence `spec-init-none`, `spec-init-pi` — route (feature vs ops) as a deterministic rule, `init` scaffolds `.specify/` without the duplicate prompts, `check` fails on a half-tree, a broken script, duplicate prompts or version skew.
- `tests/pi-speckit.sh` — create — evidence `x` (measured) — 15 pins, every check failure class built on purpose.
- `vendor/spec-kit/skills/*/SKILL.md` + `vendor/spec-kit/README.md` — change — evidence `spec-init-pi` — the local-prerequisite footer told the session to run `--integration pi`, which writes the 148K duplicate; now it says `bin/pi-speckit init .`.
- `AGENTS.md` — change — evidence `spec-init-pi` — one Engineering-defaults bullet so the route rule is loaded in every session rather than discovered here.
- `bin/pi-preflight` — change — a `speckit` check running `bin/pi-speckit check`, so a repo that drifts is caught by the blocking gate (task #689). `PI_SPECKIT_PROJECTS` overrides the default `~/Projects` root so the pin can point it at a broken fixture.

## Loops
- loop: speckit-route — metric: `bin/pi-speckit route "<task>"` first line on the 5 pinned texts, and the count of speckit runs that produce a `specs/*/spec.md` a later session actually reads — falsifier: three feature runs end with a spec nobody reopened after `implement`, or a feature costs more than 2 sessions — guard: `bash tests/pi-speckit.sh` (15 pins, twice, diffed) — probe: $HOME/.pi/agent/bin/pi-speckit route "add user authentication with acceptance criteria" — cadence: none yet; judged when the first feature repo lands
- loop: speckit-tree — metric: `bin/pi-speckit check ~/Projects` exit code and count of `ok`/`FAIL` lines — falsifier: a repo with a missing template still prints `ok`, or the check fails on a CLI upgrade without saying why — guard: `bash tests/pi-speckit.sh` (15 pins, four failure fixtures) plus `pi-preflight speckit` (blocking; pinned in `tests/pi-preflight.sh`) — probe: $HOME/.pi/agent/bin/pi-speckit check $HOME/.pi/agent — cadence: every preflight run; measured 2026-12-03: no `.specify/` repo in `~/Projects` yet, so the live line is `no .specify/ tree under ~/Projects` in 0.23 s

## Debate
- FOR: spec-kit turns "what is this feature" into five artifacts with named gates, and the skills are already loaded — for product work in `~/Projects` (pergola, synthetic-prometheus) a spec that survives the session is exactly what my prose handovers fail to do. Cost is paid once per feature, not per turn, and the CLI is offline-capable.
- AGAINST: this tree's work is overwhelmingly ops-shaped — a row, a tool, a defect, a one-file fix — and 9 skills averaging 15k bytes of instruction (34k tokens total) are a large prompt in front of a task whose answer is usually "smallest change". `--integration pi`'s duplicate prompts are evidence the tool assumes a repo owns its own copy, which this install deliberately does not.
- decision: keep, routed — because the measured split is clean: feature shape (>=2 feature signals, no ops signal) -> speckit; anything naming a defect, a row, a timer, a rename or an install -> direct, which is 100% of the work shipped in the last 24 h (job-discovery taxonomy, #635 tick rows, pi-speckit itself). The number that decided it: 30 files / 312K of scaffold for the pi integration vs 164K with `none`, and 0 ops tasks in this session's history that would benefit from a reread spec.

## Test
- red: before `bin/pi-speckit` existed, `specify init --integration pi` dropped 9 `.pi/prompts/speckit.*.md` beside 9 global skills and nothing failed — the duplicate was silent.
- green: `sh tests/pi-speckit.sh` -> 15 `ok` lines, `grep -c '^FAIL'` -> 0; `bin/pi-tool check pi-speckit` -> `ok pi-speckit` (two runs diffed); failure fixtures: missing template -> 1, broken `common.sh` -> 1, duplicate prompt -> 1, version skew -> 1, empty dir -> 0.
- tester: `self` — technique: fault — each of the four check classes was built by breaking a scaffold on purpose, and the route rule was pinned twice for byte-identical output. The preflight wiring is now attacked the same way: a coherent temp scaffold -> exit 0, one deleted template -> exit 1 naming `missing .specify/templates/spec-template.md`, and the two `pi-tool check` pins above run it twice and diff. The live check on `~/Projects` is 0.23 s and currently reports no tree to check.

## Implementation
- path: `bin/pi-speckit` — check: `bin/pi-speckit route "add user authentication with acceptance criteria"` — status: done
- path: `tests/pi-speckit.sh` — check: `sh tests/pi-speckit.sh` — status: done
- path: `vendor/spec-kit/README.md` + the 9 SKILL.md footers — check: `grep -c 'bin/pi-speckit init' vendor/spec-kit/skills/*/SKILL.md` — status: done
- path: `AGENTS.md` (Engineering defaults) — check: `grep -c pi-speckit AGENTS.md` — status: done
- path: `bin/pi-preflight` + `tests/pi-preflight.sh` — check: `bin/pi-preflight speckit` — status: done (task #689)
