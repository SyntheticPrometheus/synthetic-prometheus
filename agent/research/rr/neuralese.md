# neuralese

status: done
date: 2026-12-10
method: arXiv API seeds (4 topics queried, 25 hits screened, 4 abstracts read), then one measurement on our own journals

## Research
- `arXiv:2412.06769v4` (Coconut, Hao et al. 2024-12-09) — reasoning in the continuous hidden state instead of text: the last hidden state is fed back as the next input token; "most word tokens primarily ensure textual coherence and are not essential for reasoning" — the method replaces/widens CoT with fine-tuning, not an inference switch, so an inference-only GGUF on this box cannot do it.
- `arXiv:2507.06203v2` (survey on latent reasoning, 2025-07) — the shared claim across the family: multi-step inference "entirely in the model's continuous hidden state, eliminating token-level supervision" — training-time, and the compression is of *reasoning steps*, not of input context.
- `arXiv:2511.21581v1` (Learning When to Stop, 2025-11-26) — adaptive latent-reasoning length trained with post-SFT RL to minimize thought length — the achievable part of the idea here is not latency but *budget*: stop reasoning earlier, which this harness already controls with `thinkingLevel`.
- `arXiv:2606.27378v2` (What Makes a Latent Thought Valid?, 2026-05) — audits whether a thought representation really substitutes for written reasoning, compresses trajectories, or superposes paths; a latent thought is not readable — and every guard here is built on a readable trace (INCIDENTS, events, digests).
- `bin/pi-tok-audit` on this host, 7 days to 2026-12-10 — 150 session journals, 18.0 M chars ≈ 4.50 M tokens stored: thinking 1.20 M (26.6%), assistant text 0.72 M (16.1%), tool results 2.47 M (54.9%), user 0.10 M (2.3%); billed input 10.33 M, cacheRead 235.07 M, output 2.44 M, $3.30. Thinking is 62.5% of stored *output-adjacent* text (1.20 of 1.92 M) — that is the ceiling a latent path could address, and tool output is almost twice it.

## Tangential (2x)
- tangential: thinking-budget control (`thinkingLevel`, `pi-control`) — from neuralese — Coconut's real usable residue is "reason less", and we can measure that today without training anything; a digest that only concludes "we cannot train it" leaves the cheap 26.6% lever on the table.
- tangential: tool-result compaction (pi-local-ctx, local-slim, redaction of large command output) — from neuralese — 54.9% of stored context is tool output; any token saving that does not touch it is bounded at 27%, and a latent path touches none of it. **Shipped 2026-12-18 (task #798):** `extensions/tool-cap.ts` caps a tool result at 8000 chars with a 400-char per-line cut and an explicit marker naming a spill file holding the full text; `read` is exempt (an edit needs the bytes the model was shown). Replayed on the same window, `bin/pi-tok-audit --cap 8000 --since 7` measures 15.63 M -> 13.87 M tool chars, 11.2% of tool output and ~0.44 M tokens/week, 880 of 9,506 results touched; the largest bucket is now capped, not just measured.

## Systems impact
- `research/rr/neuralese.md` + `bin/pi-tok-audit` — create — evidence `bin/pi-tok-audit` — a measured bucket split per week, so "compaction is needed" is a number, not a feeling.
- `bin/pi-local-ctx`, `extensions/local-slim.ts` — change (later) — evidence tool results at 54.9% — the next trim targets tool output length, not the preamble, because the preamble is already 1.4k tokens.
- `extensions/tool-cap.ts`, `bin/pi-tok-audit --cap` — create — evidence `bin/pi-tok-audit --cap 8000 --since 7` — the cap on the largest bucket, and the replay that says what it saved.
- Latent-reasoning training (`models-store.json`, GGUF pipeline) — remove from consideration — evidence `arXiv:2412.06769v4` — no training path on a 2-core CPU-only host; a "latent mode" flag in `models.json` would be fiction.

## Loops
- loop: tool-cap — metric: percent of stored tool chars the live cap would remove, from `bin/pi-tok-audit --cap 8000 --since 7` — falsifier: two consecutive weeks under 2%, which would mean the tail is gone and the cap is dead weight — guard: `tests/pi-tool-cap.sh` (diffs the live cap against the metric implementation byte for byte) — probe: `tests/pi-tool-cap.sh` — cadence: weekly `audit` row reads it
- loop: thinking-share — metric: percent of stored tokens in `thinking` and of billed `output`, from `bin/pi-tok-audit --since 7` — falsifier: two consecutive weeks where thinking is under 10% of stored volume, which would mean the latent ceiling is moot — guard: `tests/pi-tok-audit.sh` — probe: `tests/pi-tok-audit.sh` — cadence: weekly `audit` row reads it

## Debate
- FOR: 26.6% of stored context and 62.5% of output-adjacent text is written reasoning; Coconut shows a trained model can carry the same steps in hidden states, and on a $3.30/week bill a 25% output cut is real money per year / AGAINST: every published latent path is a fine-tuning result (Coconut, survey, adaptive-length), this host trains nothing and serves GGUFs whose hidden states are not wired back as input; the largest bucket (tool results, 54.9%) is untouched by neuralese; and an unreadable thought breaks the evidence rule every guard here rests on
- decision: keep — because the measurable ceiling is 26.6% (62.5% of output), the cheaper half is already available as thinking budget and tool-result trimming, and no shipped method compresses *input* context into latent space without retraining

## Test
- red: before `bin/pi-tok-audit` there was no number for where session tokens go — `bin/pi-tok-audit --since 7` printed nothing that existed — green: `tests/pi-tok-audit.sh` builds a 40-char-per-bucket fixture and asserts exact chars, usage and shares — output: `pi-tok-audit: ok` (run twice, identical md5)
- tester: tester — technique: oracle — a hand-computed 10-tokens-per-bucket journal is the oracle; a wrong classifier (toolCall counted as thinking) moves a share line and fails

## Implementation
- path: bin/pi-tok-audit — check: `bin/pi-tok-audit --since 7` — status: done
- path: tests/pi-tok-audit.sh — check: `sh tests/pi-tok-audit.sh` — status: done
- path: extensions/tool-cap.ts — check: `sh tests/pi-tool-cap.sh` — status: done (task #798)
- path: tests/pi-tool-cap.sh — check: `sh tests/pi-tool-cap.sh` — status: done (task #798)
