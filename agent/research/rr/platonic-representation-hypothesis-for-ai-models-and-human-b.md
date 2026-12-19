# Platonic Representation Hypothesis for AI models and human brains

status: done
date: 2026-12-02
method: seeds -> hops -> primary sources (OpenAlex/arXiv abstracts read, not quoted from memory); every claim carries a DOI/arXiv id

## Research
- `arXiv 2405.07987` Huh et al. 2024 (PRH) — representation similarity rises across models, sizes and modalities as capability rises, converging toward "a shared statistical model of reality"; the paper measures convergence by the relative distances it induces between datapoints, not by a shared coordinate frame. This is the claim the whole page is about.
- `arXiv 2602.14486` (2026, "an Aristotelian view") — representational-similarity scores are confounded by network width/depth; their permutation-based null calibration shows "the apparent convergence reported by global spectral measures largely disappears after calibration, while local neighborhood similarity, but not local distances, retains significant agreement". So a canonical basis is a *local* claim, and any table without a null is inflated.
- `arXiv 2507.01098` (2025, perfect PRH) — for embedded deep linear networks trained with SGD, every pair of layers learns the same representation up to a rotation, and SGD finds that solution although most global minima are not Platonic. Existence proof for a shared basis in a toy class, not a licence for arbitrary models.
- `arXiv 2610.39302` (2026, JEPAs) — restates and improves the PRH using joint-embedding predictive objectives; convergence is predicted by the *training objective*, which is the variable a host can actually change.
- `arXiv 2411.04986` (Semantic hub hypothesis) — language models place semantically similar inputs from different languages and modalities near each other in one space, following the brain's transmodal semantic hub (hub-and-spoke). This is the closest published thing to the "canonical concept basis" the request asks to index, and it is testable with the same neighbourhood statistic.
- `10.3389/neuro.06.004.2008` Kriegeskorte 2008 (RSA) — representational dissimilarity matrices make brains, models and species comparable without a shared coordinate system; the bridge instrument for the brain half.
- `10.48550/arXiv.1905.00414` Kornblith 2019 (CKA) — the standard kernel-alignment similarity between two representation sets; it is also what model-brain studies use, so a cross-model CKA measured here is commensurable with the fMRI literature, subject to the calibration above.
- `10.1073/pnas.1403112111` Yamins 2014 — task-optimized hierarchical DNNs predict V4/IT responses, i.e. a linear readout from a model's features predicts cortical responses: brains and nets share a linearly readable basis in ventral vision.
- `10.1038/s42003-022-03036-1` Caucheteux & King 2022 — 102 subjects x 400 sentences (fMRI+MEG): deep language-model layers *partially* converge with brain responses, the best layer is set by the training objective (next-word prediction), and the match is layer-wise, not a global isomorphism. "Partially" is the honest verdict for the brain half.
- `10.1101/407007` Brain-Score (Schrimpf) — model-brain similarity as a public, scored benchmark rather than a rhetorical claim; the missing instrument on this host.

## Tangential (2x)
- tangential: joint-embedding predictive architectures (JEPA) as a *trained* route to one basis — from platonic-representation-hypothesis-for-ai-models-and-human-b — `arXiv 2610.39302` says the objective decides convergence, so a JEPA local model could replace prompt-mediated delegation between subagents with a latent handoff; would obsolete the per-pair ridge map.
- tangential: model-brain alignment benchmarks (Brain-Score / encoding models) as the falsifier for the human half — from platonic-representation-hypothesis-for-ai-models-and-human-b — turns "brain-like" into a score run here, and would let a local model be ranked as a model of cortex rather than of text.
- tangential: cross-lingual semantic hubs and bilingual lexicon induction — from platonic-representation-hypothesis-for-ai-models-and-human-b — a latent interlingua is the same claim one modality over; if hub alignment is language-pair specific, it is model-pair specific too.
- tangential: permutation nulls for representation similarity — from platonic-representation-hypothesis-for-ai-models-and-human-b — without one, every canonical-basis number on this host is inflated (a pure-noise pair scores 0.39-0.44 raw CKA, measured here); would remove any digest table that reports raw CKA alone.

## Systems impact
- `bin/pi-interlingua` — create — evidence `arXiv 2405.07987`, `arXiv 2602.14486` — gives a null-calibrated, reproducible answer to "can model A's latent space be used in model B" on this host, per model pair.
- `research/latent-space-index.md` — create — evidence `arXiv 2411.04986` — the index the request asked for: one row per paper and per measured model pair, append-only, with the repro command.
- `skills/delegate/SKILL.md` — change — evidence `arXiv 2602.14486` — a dispatch could pass an embedding instead of a prompt only where `top1_mapped` is far above chance; the measured pair numbers here decide that per pair, not globally.
- `goals/local-share` — change — evidence `10.48550/arXiv.1905.00414` — latent handoff removes generation tokens but costs 0.79 s per sentence to embed on this CPU (measured), so it buys token budget, not wall-clock; the goal's metric is inference units, so it does not move it by itself.
- `~/.pi/agent/memory` — create a source row citing this digest — evidence `10.1038/s42003-022-03036-1` — makes the finding recallable at session start instead of re-researched.

## Loops
- loop: interlingua-instrument — metric: the top-1 mapped recall gap between a linearly related synthetic pair and an unrelated one, printed by the pinned test (measured gap 1.0 vs 0.067 mapped, 0.033 = chance on the unrelated pair) — falsifier: gap < 0.5 or |cka_z| >= 5 on the unrelated pair after any edit to measure() — guard: `sh tests/pi-interlingua.sh` — probe: `sh tests/pi-interlingua.sh` — cadence: none — a model-pair measurement is per-pair, not periodic; the instrument itself is pinned by `pi-tool check` and `pi-preflight`'s tools check.

## Debate
- FOR: every model we run already carries a geometry of the world; measuring whether it is shared costs one embedding pass (0.79 s per sentence, measured) and a matmul, and when it holds we can hand off embeddings instead of prompts — measured same-family cross-scale top-1 recall (Qwen3-0.6B -> Qwen3-1.7B) 0.56 against a chance of 0.02 and a shuffled control of 0.10.
- AGAINST: `arXiv 2602.14486` shows the global convergence number is largely a scale artefact (and the one pair measured here IS a scale change, cka_z 82.1 on 0.755 raw), so a "universal latent space" table invites exactly the overclaim this run could have made; and a failed map is a *silent* meaning loss — a wrong text at least reads as wrong. The honest claim is local neighbourhood agreement on one 200-sentence corpus, not a canonical basis.
- decision: keep — because the null-calibrated cross-scale retrieval is 0.56 vs 0.10 under a shuffled-target map, so the map carries structure; the page records the number and the corpus instead of the word "universal".

## Test
- red: raw CKA calls two *independent* 96-dim Gaussian spaces 0.39-0.44 similar (5 seeds, measured 2026-12-02), so a "canonical basis" table built on raw CKA passes a 0.3 threshold with pure noise — that was the state of the evidence before this run.
- green: `bin/pi-interlingua measure t_A.json t_B.json` (related) → `cka 0.8094 / cka_null_mean 0.3064 / cka_z 47.2 / top1_mapped 1.0 / top1_shuffled 0.067 / chance 0.033`; `measure t_A.json t_C.json` (independent) → `cka 0.3878 / null 0.39 / cka_z -0.4 / top1_mapped 0.033 = chance`. Test suite: `sh tests/pi-interlingua.sh` → 11 ok, rc 0.
- tester: `worker` — technique: boundary (n=5, NaN/inf, d=0, 1e9 DC offset, ragged and dict-shaped JSON) — found 6 defects: kNN jaccard read 1.0 for any n<=KNN_K+1 because it silently used all rows; n=4..7 read top1 1.0 because the test fold was one row; non-finite cells printed nan with rc 0 and invalid JSON; a rotated copy with a 1e9 offset measured at chance; TypeError escaped the loader; d=0 and bool cells accepted. All fixed and pinned in the test.

## Implementation
- path: `bin/pi-interlingua` — check: `bin/pi-tool check pi-interlingua` (ok) and `sh tests/pi-interlingua.sh` (11 ok) — status: done
- path: `research/latent-space-index.md` — check: `grep -c "^| \`" research/latent-space-index.md` (9 paper rows) — status: done
- path: `research/rr/interlingua-corpus-200.txt` — check: `wc -l research/rr/interlingua-corpus-200.txt` (200) — status: done
- path: `research/rr/platonic-representation-hypothesis-for-ai-models-and-human-b.md` — check: `bin/pi-research check` (gate 0) — status: done
- path: `research/latent-space-index.md` — measured Qwen3-0.6B vs Qwen3-1.7B over 200 sentences: cka 0.755, null 0.059, cka_z 82.1, knn_jaccard 0.369, top1_mapped 0.56 vs 0.10 shuffled, chance 0.02 — check: `bin/pi-interlingua measure emb_qwen3_0.6b.json emb_qwen3_1.7b.json` — status: done
