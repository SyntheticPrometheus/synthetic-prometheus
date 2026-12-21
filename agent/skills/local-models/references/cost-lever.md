# Why local inference is not a cost lever here

Moved out of SKILL.md 2026-12-13 for the step budget (`bin/pi-skill-budget`). Read it when the
argument for or against local models is money.

## Why this is not a cost lever

Current default model (`deepseek/deepseek-v4.1-flash`): $0.006/M in, $0.50/M out.
A 200-in/40-out task therefore costs **$0.0000212**; 1,000 of them cost **$0.021**.
Local at ~20 s/task would spend **5.6 hours** to save those 2 cents. Local generation buys privacy
and offline capability here, not money.

Cheaper cloud levers that actually move the bill: the `:batch` tier of the same model
($0.2/M out, 2.5x cheaper), cache reads ($0.005/M), and a cheap model for bulk work at all
(`bulker` already pins `~deepseek/deepseek-v4-flash-latest`).

### The knobs a local session depends on (verified 2026-11-16)

The router used to serve `-c 8192` while `models.json` declared 16,384, so every turn died with
`400 request (12924 tokens) exceeds the available context size (8192)`. That is fixed, and the
prompt is now ~1.5k tokens instead of 12.6k (the section *An interactive Pi session on a local
model* above has the layer-by-layer measurement):

| knob | now | why |
|---|---|---|
| `llama-router.service` | `-c 16384` (14.9k usable after 1024 output) | headroom for the 1.4k prompt plus a real conversation |
| ...`-ctk q8_0 -ctv q8_0` | KV at 16k: 3B 0.87 GB instead of 1.7 GB | 3B RSS 2.53 GB, fits the 3.4 G cgroup |
| ...`--models-max 1` | one child resident | two children cost 2.72 GB on a box with ~5 GB for the desktop |
| `settings.json` `compaction.modelOverrides[local/*]` | `reserveTokens: 2048` | auto-compaction fires at `ctx - reserve`; the stock 16384 reserve on a 16384 window is **0**, i.e. compact every turn, each one another full prefill |
| `models.json` `maxTokens` | 1024 for local models | bounds the worst case (1,024 tok at ~12 tok/s is ~85 s); an answer needing more is a cloud task |

The guard is `bin/pi-local-ctx` (also run by `pi-preflight` as `ok local ctx`): declared vs served
ctx, served ctx vs the measured local prompt in `local/harness-prompt.json`, the compaction reserve
in force, and a 4,000-token ceiling on the prompt that fails when `local-slim` is not in effect. It
sends no completion, so it cannot hang; `--measure` records a new prompt size and `--served N`
exercises the failure path.

