# Universal Latent Space / Canonical Concept Basis — index

One page, append-only. The question: do different representers of the world (two local models, a
model and a brain) place the same things near each other, closely enough that one can be *used* in
the other's place without a text round-trip?

Rule for every row: a number with its null. Raw CKA is not evidence on its own — a permutation null
lifts an unrelated 96-dim pair to ~0.39 (measured 2026-12-02, `bin/pi-interlingua`). `cka_z` and the
mapped top-1 recall are the honest columns; chance is 1/test_n.

## Papers

| id | what it establishes | how it bears on a canonical basis |
|---|---|---|
| `arXiv 2405.07987` Huh et al. 2024, PRH | representation similarity rises across models, sizes and modalities as capability rises | the hypothesis being tested; states convergence, measures it by relative distances only |
| `arXiv 2602.14486` 2026, Aristotelian view | similarity metrics are confounded by width/depth; after permutation-null calibration global spectral convergence "largely disappears", local neighbourhood similarity survives | the calibration this machine must use; kills any raw-CKA table |
| `arXiv 2507.01098` 2025, perfect PRH | for embedded deep linear nets under SGD, every layer pair learns the same representation up to rotation | existence proof for a canonical basis, not a general one |
| `arXiv 2610.39302` 2026, JEPAs | restates and improves PRH with joint-embedding predictive objectives | predicts *which* training objectives converge |
| `10.3389/neuro.06.004.2008` Kriegeskorte 2008 | RSA: compare representational dissimilarity matrices across brains, models, species | the bridge instrument between the AI half and the brain half |
| `10.48550/arXiv.1905.00414` Kornblith 2019 | CKA, the standard model-model similarity | same family of metric used against fMRI, so cross-model and model-brain numbers are commensurable — with the null caveat |
| `10.1073/pnas.1403112111` Yamins 2014 | task-optimized DNNs predict V4/IT responses; a linear readout from net features to cortex works | brains and nets share a linearly readable basis in ventral vision |
| `10.1038/s42003-022-03036-1` Caucheteux & King 2022 | 102 subjects x 400 sentences (fMRI+MEG): language-model layers partially converge with brain responses, best layer set by the next-word objective | "partial convergence" is the honest verdict for the brain half; no global isomorphism claimed |
| `10.48550/arXiv.2411.04986` Semantic hub hypothesis | LMs put semantically similar inputs from different languages/modalities into one space, mirroring the brain's transmodal semantic hub | the closest published thing to a canonical concept basis; a latent interlingua is this claim, one modality over |

## Model pairs measured on this host

Corpus: 200 sentences (8-28 words) sampled deterministically from `~/.pi/agent/research/**` and
`~/.pi/agent/skills/*/SKILL.md`; mean-pooled final-layer embeddings from `llama-server
/embeddings`; ridge map fitted on 75% of rows, top-1 retrieval on the other 25%.

| pair | cka (raw) | null mean | cka_z | kNN jaccard | top1 mapped | top1 shuffled | chance |
|---|---|---|---|---|---|---|---|
| Qwen3-1.7B-Q4 vs Llama-3.2-3B-Q4 (cross-family) | not measured | — | — | — | — | — | — |
| _why:_ the 3B embed pass did not finish (llama-server was killed under memory pressure on this 7.7 GB box); the fetch is 2m41s for 200 sentences at 0.6B and ~4x that at 3B, so run it detached with `pi-done` and nothing else loaded | | | | | | | |
| Qwen3-0.6B-Q8 vs Qwen3-1.7B-Q4 (same family, 3x scale) | 0.755 | 0.0594 | 82.1 | 0.369 | 0.56 | 0.10 | 0.02 |

Reproduce: `bin/pi-interlingua fetch --port 8814 --corpus sents.txt --out b.json` then
`bin/pi-interlingua measure a.json b.json`.

## What would change the page

- A pair with `cka_z < 5` and `top1_mapped <= 2x chance`: the basis is pair-specific, so a latent
  handoff needs a map per pair and a measurement before use.
- Brain-side: a Brain-Score or encoding-model number run on *this* host's models, not a citation.
