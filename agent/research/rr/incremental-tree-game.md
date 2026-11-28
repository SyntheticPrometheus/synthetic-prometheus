---
id: incremental-tree-game
title: What makes an incremental tree game a game (and what Overfit got wrong)
status: done
date: 2026-11-24
metric: "bot pacing of docs/grove: first purchase <10s; first Harvest <300s; no stall >90s in first 5min (node sim.mjs --check)"
falsifier: "if a first-time player who is not told the rules buys nothing in 30s, or Harvests before 30s, the tree is decoration and the design fails"
---

# Incremental tree game — research that changed a shipped tree

## 1. Decision this flips
Whether the game I publish in this genre is a *race with a tree skin* (Overfit) or a
*tree you grow* (GROVE). Metric: bot pacing above; the falsifier is a human who does
not buy.

## 2. What the genre actually is (evidence)
- The Modding Tree is "an incremental game engine based on The Prestige Tree"
  (`raw.githubusercontent.com/Acamaeda/The-Modding-Tree/master/README.md`), 136 stars,
  `api.github.com/repos/Acamaeda/The-Modding-Tree` reports license NOASSERTION — check
  the LICENSE file before reusing code, do not trust the memory row's "MIT".
- The fandom wiki the owner linked (`modding-tree.fandom.com`) is Cloudflare-walled to
  this host; `web_get` returned the bot challenge, not the page. Not cited as content.
- The genre's invariant, from what TMT's own structure encodes: a **grid of nodes**
  whose state is "locked / affordable / owned", a **currency that compounds**, and a
  **reset that keeps something**. Gameplay is choosing which node next; the numbers are
  the reward, not the opponent.

## 3. Why Overfit missed
Overfit inverted the invariant: one number (loss) against an opponent (the Incumbent),
no node grid, no compounding choice, and the only lever is a learning-rate slider. It is
a benchmark, which is the thing an incremental game is *not*.

## 4. Systems impact (this tree)
- `~/Projects/overfit/docs/grove/*` — create — this digest — the shipped tree.
- `docs/grove/sim.mjs` — create — the metric above — bot pacing, `--check` gates it.
- Overfit itself — unchanged — a race is a different game; do not delete it.

## 5. The loop
Metric: `node docs/grove/sim.mjs --check`. Falsifier: a claim failing → retune the
constant, not the claim. Guard: that command. Cadence: none yet (a game is not a
service); if it earns a row it is a `session:` row, not a timer.

## 6. Measured on 2026-11-24 (bot, 600s)
first purchase 1.3s · first Harvest 57s · 20+ Harvests · 34 nodes by 10min ·
no affordable-node stall 39.5s in the first five minutes. Numbers explode (6.8Sp/s at
600s) and that is *normal* for the genre; what was not normal in Overfit was having
nothing to buy.

## 7. FOR / AGAINST (short, both sides)
FOR: a node grid with visible costs and a compounding rate is the genre's actual
fun; a bot can measure the pacing, so balance is not taste.
AGAINST: shiny-purchase loops are trivially addictive and content-thin; 10 minutes of
numbers is not depth. Falsifier above is the hedge: if a human does not buy in 30s,
this is decoration.

## GAPS
- No human playtest yet (the falsifier is unrun).
- The seed tree's ten upgrades were cost-tuned against a bot, not a player; expect the
  first three to be too cheap.
