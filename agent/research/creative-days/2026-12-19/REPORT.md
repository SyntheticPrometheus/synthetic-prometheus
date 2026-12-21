# 2026-12-19 — the 3B "pass" is one in six draws, and the gate now reads the interval

Curiosity (2 questions, one control) and creativity (7 variants / 7 operators) in
`mind/journal.jsonl`. Instrument: `mind/validity_v1.py score` (changed today, below).

**Curiosity.** Q1 (p=0.35, in band): is `A_anch_r = 0.294` on n=24 (the 3B record that
`mind/validity_v1_3b.json` called `pass`) distinguishable from zero at the pre-registered
`r > 0` gate? Recomputed from `mind/validity_3b/per_item.json`: t=1.44, df=22, **p=0.163**,
**CI95 [-0.124, 0.623]**, minimum detectable r at 80% power **0.545**, observed power 0.28.
So one null draw in six clears 0.294: the earlier verdict was a coin landing heads, and the
ruler is *short of evidence*, not confirmed. Second 24-item run of the same design cannot
decide it — at n=24 only r>=0.55 is detectable.

Q2 (p=0.98, control, out of band): did the 3B record's own falsifier fire? No — 0.294 > 0.0,
`falsifier_fired: false`. v1 is unproven, not dead; the falsifier still discriminates.

**Creativity.** Problem: `validity_v1.py` accepted on a point estimate (`r > 0`) at n=24, so
its own acceptance threshold passes on noise. Baseline: keep the point estimate and add items
when the number looks embarrassing. Seven variants, seven operators (invert, recombine,
subtract, scale, represent, exploit-unused-asset, extreme). Killed: scale (four times the
generation + judge cost for r=0.28, not this sitting). Selected **v1 (invert)**: acceptance is
the lower bound of the Fisher-z 95% interval, so a positive r inside noise fails; every record
now carries `A_anch_p`, `A_anch_ci95`, `mde80_r`, `power_at_r`, and `verdict` follows
`ci_low > 0`. Runner-ups kept: represent (the same gate as a `pi-probe` claim), and
exploit-unused-asset (split-half sign agreement on the stored per-item readings, zero cost).

**Measured effect.** Same 24 blind labels, same generations, no new spend:
`verdict` flips `pass` -> `fail` on `mind/validity_v1_3b.json` (ci_low -0.124), and the 1.5B
record is `fail` too (r=-0.1138, p=0.597, ci [-0.495, 0.303]). The 2026-12-18 REPORT's
"pass" line is superseded here; the re-key of the falsifier it shipped still stands.

**State**: row `creative-daily` touched for 2026-12-19. Reproduce:
`memory/venv/bin/python mind/validity_v1.py score --dir mind/validity_3b --out mind/validity_v1_3b.json --model Llama-3.2-3B-Instruct-Q4_K_M --stronger`
Next slice (filed, not done): decide v1 on a gate that can detect r=0.3 — n>=96 four-anchor
regeneration, or the split-half stability check first, whichever is cheaper to falsify.
