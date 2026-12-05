# new Google models on OpenRouter

status: done
date: 2026-11-29
method: OpenRouter catalog API (primary), local settings/models-store, red-run of the new guard

## Research

- `openrouter.ai/api/v1/models` (fetched 2026-11-29T18:52Z, 498 models) — Google entries created in the last 21 d: `google/gemini-4-neon` $3.00/$15.00 per M (2026-11-18), `google/gemini-4-hydrogen` $1.50/$7.50 (2026-11-12), `google/gemini-4-carbon` $2.00/$10.00 (2026-11-10), `google/gemini-omni-1.2-flash` $1.50/$9.00 (2026-11-05, video gen); all 1M ctx except omni (131k).
- `~/.pi/agent/settings.json` + `models-store.json` — this host's default is `deepseek/deepseek-v4.1-flash-1017` at $0.15/$0.60 per M, 1,048,576 ctx, measured at 92.9 % of spend; Gemini 4 Hydrogen is therefore 10.0x input / 12.5x output, and the cheapest paid Google model (`gemini-3.1-flash-lite`, $0.25/$1.50) is 1.7x/2.5x. No new Google model is a runway win.
- `google/gemma-4-26b-a4b-it:free` and `google/gemma-4-31b-it:free` — $0, 262k ctx, but both answered HTTP 429 `limit_source: upstream_provider_shared_pool` (Google AI Studio) in 0.13–0.28 s on two attempts: a $0 tier that does not serve is not capacity a row can plan around.
- `openrouter.ai/api/v1/models` screened by price instead of vendor — 6 models no dearer than the default on both axes in 21 d: `tencent/hy4-flash` $0.04/$0.14 (1024k ctx, 3.75x cheaper per output token), `thinkingmachines/inkling-2-mini` $0.06/$0.24, `upstage/solar-pro-4-contributor` $0.09/$0.36, `meta/muse-ember` $0.10/$0.50, `nex-agi/nex-n2.6` $0.12/$0.40, `thinkingmachines/inkling-2-small` $0.15/$0.50. The cheaper neighbours of the default are the real lever; Google is not one of them.
- `bin/pi-techwatch` was the only watcher that already runs weekly on this box and had no source for cloud pricing — the question in this run was answerable by a text message rather than by the agenda, which is the defect the change below removes.

## Tangential (2x)

- tangential: `tencent/hy4-flash` and `inkling-2-mini` as the default model — from new-google-models-on-openrouter — a 3.75x/2.5x cheaper output token on a 1M-ctx model moves runway per day directly, and the guard below now surfaces every such arrival without a text.
- tangential: the `:free` tier is upstream-rate-limited, not free — from new-google-models-on-openrouter — retires the temptation to route `bulker`/local-batch residue to $0 cloud models: the same 429 would hit mid-fan-out.

## Systems impact

- `bin/pi-techwatch` — change — evidence `or:tencent/hy4-flash` — adds a sixth source that admits a new OpenRouter model only when it is no dearer than settings.json's `defaultModel` on both token axes with >=128k ctx, so the 21 d `techwatch` row answers "did anyone undercut us?".
- `tests/pi-techwatch.sh` — create — evidence `pins-baseline.json` — 12 assertions over an offline fixture pin admission, the six exclusion edges, dedupe, and a blind source failing loudly.
- `tests/pins-baseline.json` — change — evidence `pi-tool pins` — `pi-techwatch` leaves the unpinned set (the ratchet may shrink, never grow).
- `settings.json` `defaultModel` — change — evidence `settings.json` — **not applied**: no Google model qualifies, and swapping the default is a separate measured decision on `hy4-flash`.

## Loops

- loop: cloud-price-watch — metric: new OpenRouter models priced no dearer than settings.json's defaultModel on both axes at >=128k ctx (today 6, none Google; `bin/pi-techwatch --sources openrouter --dry-run`) — falsifier: a Google model at <=$0.15/$0.60 per M with >=128k ctx appears, or `hy4-flash` fails as a default in its own eval before 2026-12-29 — guard: `tests/pi-techwatch.sh` (12 offline assertions) — probe: `bin/pi-techwatch --sources openrouter --dry-run` — cadence: agenda row `techwatch` (7 d), no new timer

## Debate

- FOR: the catalog is the only place a 3.75x price cut shows up, this host pays 92.9 % of its bill to one model, and the owner had to text a question to learn the answer — a weekly comparison costs seconds of CPU and removes that question.
- AGAINST: more machinery for a signal that moves a few times a quarter; the watcher already runs weekly and a human could re-read the catalog by hand.
- decision: keep — because the measured hit rate is 6 useful non-Google candidates in 21 d against 0 Google ones, i.e. the source pays for itself on vendors nobody asked about, for one function plus one offline test.

## Test

- red: first run of `tests/pi-techwatch.sh` printed `FAIL hit count wrong: 2 new hit(s)` — the default model was admitted as its own discovery — then 12x `ok`, exit 0.
- green: `tests/pi-techwatch.sh && bin/pi-tool check pi-techwatch` — 12 ok lines, exit 0, and the tool passes twice with identical output.
- tester: self — technique: boundary — enumerated the exclusion edges (`:free`, `:batch`, `~alias`, stale, 8k ctx, one-axis-dearer, unreadable payload) as assertions; the unreadable catalog must exit 1 so a blind source cannot pass quietly.
- live: `bin/pi-techwatch --sources openrouter --dry-run` — 6 hits, all listed in Research, none Google.

## Implementation

- path: `bin/pi-techwatch` (`or_catalog`, `--sources`, `PI_TECHWATCH_DIR`/`PI_TECHWATCH_SETTINGS`/`PI_TECHWATCH_OPENROUTER`) — check: `tests/pi-techwatch.sh && bin/pi-tool check pi-techwatch` — status: done
- path: `tests/pi-techwatch.sh` — check: `tests/pi-techwatch.sh` — status: done
- path: `tests/pins-baseline.json` — check: `bin/pi-tool pins` — status: done
