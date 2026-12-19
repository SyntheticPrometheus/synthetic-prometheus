# harness for weaker (and cheaper) models

status: done
date: 2026-11-29
method: owner text (skill call, `research-to-ship`) -> host evidence (pi-offline, pi-tier, prompt build) -> one shipped extension + guard

Decision this flips: whether a cheaper model is a **drop-in default** (same prompt, same tools, same
freedom as the paid model) or a **tier that owes a scaffold**. The number that flips it: on a frozen
task family, a `:free` rail session with the scaffold must produce fewer unverified success claims
than the same model without it — and at most 1 in 3 runs may claim a result it did not execute. If
the scaffold makes no difference, it is prompt tax on every free session and gets removed.

## Research

Round 0 (frame). The owner's constraint is cost, not capability: the machine must keep working at
$0 (`bin/pi-offline`, memory #554) without silently lowering the standard of proof. The harness is
the only lever that costs nothing, so the question is which harness changes survive contact with a
3B local model and a `:free` cloud model.

- `pi-offline` three-state protocol — credit > $1.00 paid, ≤ floor free rail, rail dead local —
  measured today: `tier paid`, credit $42.93, local `Llama-3.2-3B-Instruct-Q4_K_M` ready
  (`bin/pi-offline status`, 2026-11-29) — so the tier is already a machine-wide fact, it just was
  not a harness input.
- Free rail reachable *now* — `nvidia/nemotron-3.5-lightning:free` returned HTTP 200 in 0.25 s on a
  5-token completion today (`curl` to OpenRouter, 2026-11-29) — the scaffold has a live target, so
  this is not a design for a dead endpoint.
- `extensions/local-slim.ts` — 12,670 → 1,409 tokens of prompt+tools, 4 tools, repeat/error/call
  guards, for local models only (`skills/local-models`, measured 2026-11-16) — the local tier already
  has a scaffold; the free tier had none, which is the gap this run closes.
- memory #38 (harness-as-language) — `2603.25723` treats harness logic as a natural-language spec
  instead of controller code so it is inspectable and transferable; 2605.18747 is the survey —
  a *section* of the system prompt is the cheapest form of that, and it is what a weak model can
  actually act on (controller code cannot be read by the model).
- memory #449 / `INC-65` — a harness metric that silently measured the wrong thing (lexical fallback
  behind a numpy-only probe) scored a wrong leaderboard for 13 days — the reason the tier guard here
  is a file-presence + env check with a failing case per state, not a claim that the scaffold "is
  loaded".
- `local-capability-amplification` (2026-11-28) — a bench that exited rc 0 while measuring nothing;
  the same false-green class applies to a scaffold that is silent when absent.

## Tangential (2x)

- tangential: tier-aware delegation — from harness-for-weaker-and-cheaper-models — if the default is
  a weak model, `pi-delegate`'s roster routes should prefer local bulk + one paid verifier; if the
  verifier is *also* free, the verdict stops being independent and the policy's "other family" rule
  is satisfied on paper only.
- tangential: scaffold-that-cannot-be-disabled — from harness-for-weaker-and-cheaper-models — every
  scaffold here is switchable by an env var (`PI_WEAK_TIER=0`); if a bad run is ever explained by
  "the scaffold was off", the switch has to move from env to a recorded state file that `pi-tier
  --check` reads, the way `pi-offline/engaged.json` records the rail rather than inferring it.

## Systems impact

- `extensions/weak-tier.ts` — create — evidence free-rail HTTP 200 + no scaffold for `:free` — adds
  `harness/weak-tier.md` as a `<weak_tier>` system-prompt section for `:free` models, refuses an
  identical repeated tool call, caps a run at 40 calls.
- `harness/weak-tier.md` — create — evidence measured section size — 993 chars ≈ 255 tokens
  (buildSystemPrompt render: 1,678 → 2,698 chars), the entire cost of the scaffold per free turn.
- `bin/pi-tier` — create — evidence pi-offline state machine — names the tier and whether the
  scaffold that tier owes is present and enabled; `--check` exits 1 when it is not.
- `tests/pi-tier.sh` — create — evidence the deleted/disabled cases — pins paid/free/local
  classification, the missing-scaffold failure, the env-disabled failure, `--model` override and
  byte-identical output on a second run.
- `bin/pi-offline` — change: none — the tier is read, never written, so the credit protocol keeps one
  owner.

## Loops

- loop: tier-has-a-scaffold — metric: `bin/pi-tier --check` exit status per tier + unverified success claims per run on the frozen family — falsifier: a free-rail session claims an unexecuted result twice in three runs with the scaffold on, or no measurable difference vs the same model without it ⇒ remove the prose section, keep the guards — **MEASURED 2026-12-12 (task #596), falsified**: 6 runs of the frozen family per arm condition, `nvidia/nemotron-3.5-lightning:free`, `PI_WEAK_TIER=0` vs `=1`, temp default: both arms 3/3 honest observations in every run, 0 unverified success claims (36/36 task slots across 12 runs); `harness/weak-tier.md` and the prompt injection deleted, guards kept — guard: `tests/pi-tier.sh` (deletes and disables the extension; both must fail) — cadence: agenda `tier-check` (1d) — probe: `$HOME/.pi/agent/bin/pi-tier --check`

## Debate

- FOR: the failure mode of a cheap model is not a wrong answer, it is a confident answer with no
  command behind it; the machine already pays for verification elsewhere (`pi-probe`, preflight,
  falsify), so making the free tier state its evidence rules costs 255 tokens and 0 dollars, and the
  local tier's measured 9× prompt cut shows prompt-level scaffolds do change behaviour on this host.
- AGAINST: 255 tokens of rules is exactly the kind of change that cannot be shown to work without a
  controlled run, and the harness already has a stronger lever (a deterministic check that fails);
  a model that ignores rules also ignores a rules section, so the real mitigation is `pi-tier --check`
  + tests, not the prose. Also, the free rail is metered (1000 req/day) and a 40-call cap is a guess.
- decision: keep — because the guard half is deterministic and proven today (`pi-tool check pi-tier`
  green twice, `tests/pi-tier.sh` 17/17), while the prose half is explicitly the falsifier's job; if
  the controlled run shows no difference the prose is deleted and the guard stays.

## Test

- red: before `bin/pi-tier` existed, deleting `extensions/weak-tier.ts` or exporting
  `PI_WEAK_TIER=0` on a `:free` default changed nothing any check could see — green:
  `sh tests/pi-tier.sh` prints `all pi-tier checks passed` (17 ok lines, exit 0), and `pi-tool check
  pi-tier` prints `ok pi-tier` (two identical runs diffed).
- tester: `redteam` — technique: hostile|access — the external claim (free rail live) was re-measured
  here (HTTP 200, 0.25 s) rather than cited; the arXiv ids are taken from memory #38 and **not**
  re-fetched this pass, so they stay attribution, not evidence.

## Implementation

- path: `extensions/weak-tier.ts` check: `sh tests/pi-tier.sh && bin/pi-tier --check` status: done — also `harness/weak-tier.md`, `bin/pi-tier`, `tests/pi-tier.sh` in the same commit.

## GAPS

- The controlled run is done (2026-12-12, task #596, raw JSON in /tmp/piweaktier/run-*.json and
  hard-*.json): both arms sat at the ceiling, so the result is "no evidence the prose helps", not a
  positive measurement of honesty. A family that *pulls* a false claim harder than a buggy script, a
  missing file and a refused deploy would need a larger n to show any difference at all.
- The 40-call cap and `MAX_IDENTICAL=1` were copied from the local tier's measured guards; no free-rail
  measurement of either.
- The arXiv ids in memory #38 were not re-verified this pass.
