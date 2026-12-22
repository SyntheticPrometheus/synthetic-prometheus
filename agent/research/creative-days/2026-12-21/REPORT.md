# 2026-12-21 — the spend residue is an unindexed calls problem, not a pricing problem

Curiosity (2 questions) and creativity (7 variants / 6 operators) in `mind/journal.jsonl`.
Target: the `spend-audit` residue, $4.34 of $5.84 unattributed (memory #801).

**Curiosity.** Q1 (p=0.5, in band): is the residue provider pricing drift on logged calls, or
dollars on calls the audit cannot join? **Logging gap.** Six sampled rows matched the biller
exactly — `total_cost` from `GET /api/v1/generation?id=` equals the logged `cost` to the cent
(`api_total 0.001486`, delta `0.000000`) — while 76 of the 121 rows in `burn/calls.jsonl` carry a
delegate-run id in the `generation` field instead of a `gen-` id. Unpriced dollars are rows
nothing can join.

Q2 (p=0.9, wrong): "generation ids expire too fast to join historical calls". No —
`gen-1797309132-kjfTsLFbNtwVBqD7uTf8` (2026-12-14) still returned `total_cost` and token counts on
2026-12-21, six days later. The join is retroactive, so the existing residue is recoverable by
backfilling, not just future-proofed.

**Creativity.** Problem: attribute the residue. Baseline: re-parse every transcript, re-price it
locally, call the difference the residue. Seven variants, six operators (exploit-unused-asset,
invert, recombine, subtract, analogize, scale, represent). Selected **exploit-unused-asset**: the
`generation` id is already on every row, so read cost from the biller instead of re-estimating it.

**Measured effect.** 6/6 lookups exact, 0 delta, ~0.3 s per call; the 45 `gen-` rows are all
attributable and the 76 delegate rows are the whole gap. Runner-up: analogize (count id-less rows
as a drop counter) — the same finding expressed as a metric, still unwired.

**Remainder filed:** task #1097 — delegate paths must store the provider generation id, which is
the only thing standing between the audit and a zero residue.

**Selection premium: −0.02** — the selected variant was chosen on evidence cost (three curl
calls) over originality; logged rather than argued away.
