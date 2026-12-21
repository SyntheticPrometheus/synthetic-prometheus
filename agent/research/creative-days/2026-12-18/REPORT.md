> Correction 2026-12-19: the `pass` below is superseded — A_anch_r=0.294 at n=24 has p=0.163, CI95 [-0.124, 0.623]; see `research/creative-days/2026-12-19/REPORT.md`.

# 2026-12-18 — the 3B splits v1's two readings, and the falsifier turns out to be mis-keyed

Curiosity (2 questions, one a control) and creativity (8 variants / 8 operators) in
`mind/journal.jsonl`. Instrument: `mind/validity_v1_gen.py` (new) + `mind/validity_v1.py score`,
record `mind/validity_v1_3b.json`, both batches complete (12 free + 24 anchored).

**Curiosity.** Q1 (p=0.45, in band): does a ≥3B instruct regenerator change v1's verdict on the
same 24 blind labels? Measured with `Llama-3.2-3B-Instruct-Q4_K_M`, labels unchanged:
**A_anch_r = 0.294** (the pre-registered acceptance: r > -0.15 *and* r > 0 → **pass**),
**B_free_r = -0.0573**, `B_anch_r = -0.0126`. The shipped embedding ruler reads -0.1534 here.

So the two readings disagree: the pre-registered primary passes on a 3B, while the falsifier —
which was written against the *secondary* `B_free` reading — fires ("dead if ≥3B leaves B_free
below 0.50"). A falsifier keyed to a different reading than acceptance is not a falsifier: it
can kill a claim its own primary just confirmed. **v1 is not dead and not confirmed**: it is
undecidable from `validity_v1.json` as shipped, and the defect is in the falsifier's wording,
not in the ruler. Next slice: re-key the falsifier to `A_anch` (the reading acceptance uses) with
an explicit threshold, and re-score the 1.5B on the same batch.

Q2 (p=0.95, control, out of band): did the anchored batch land in the same sitting? First read
said no (record `free-batch-only`, `A_anch_r` null); it completed a few minutes later — 24
anchored generations — and re-scoring the same directory gave the numbers above. The partial
record is what nearly shipped a wrong verdict, which is why `score` now scores whichever batch
exists and says which.

**Creativity.** Problem: `mind/validity_v1.json` carries its falsifier as prose that nothing
executes, and — measured above — it names the wrong reading. Baseline: *leave the falsifier as
an English sentence in the JSON and hand-build generation files whenever a stronger model
arrives.* Eight variants, eight operators (invert, recombine, subtract, exploit-unused-asset,
represent, scale, extreme, compose). Screened out: subtract (deleting the path loses why),
scale (a 6-label pre-screen saves a cost that is already zero tokens), extreme (unverifiable
today). Selected **v1 (invert)**: the falsifier becomes an exit code — a `pi-probe` claim whose
killer command reads the record — so the agenda's `probe-review` row executes it instead of a
session choosing to remember. Kept with it: v2 (recombine — validity falsifiers live under
`pi-probe`), v5 (represent — `score --out` keeps one record per model instead of overwriting),
v8 (compose — `validity_v1_gen.py` generates, `score` reads whichever batch exists).

**State**: row `creative-daily` touched for 2026-12-18. Reproduce:
`python3 mind/validity_v1_gen.py --model Llama-3.2-3B-Instruct-Q4_K_M --dir mind/validity_3b`
then `memory/venv/bin/python mind/validity_v1.py score --dir mind/validity_3b --out mind/validity_v1_3b.json --model Llama-3.2-3B-Instruct-Q4_K_M`
(the venv python is required for the MiniLM import; stock `python3` reports "no embedding model").
