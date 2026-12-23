# The $1.71 spend residue, split (2026-12-22, task #1110)

Instruments: `bin/pi-spend-audit --since 2026-12-16 --sources --json` and
`burn/arrears-probe-2026-12-22.json` (opened 07:23:34, closed 07:36:47, 13.2 min, 31 logged calls).

## The probe's two numbers

| quantity | value |
|---|---|
| counter delta (`provider_delta`) | +0.026138 |
| charges logged in the same window (`logged_delta`) | +0.025183 (31 calls) |
| difference (`unlogged_delta`) | +0.000955 (3.7% of delta) |

The window contained local calls, so the probe refuses to name arrears (by design: a window with
a logged request cannot attribute). What it does establish is the *booking lag*: the counter was
within $0.001 of this host's own logged charges over 13.2 minutes, so the counter tracks this
key's calls in near real time rather than in arrears. It saw no second holder's movement worth
naming. The "$0.10/day if continuous" extrapolation this line first carried is **falsified** by the
hourly series that followed it (`pi-spend-hours`, 12:21:45→17:20:57): residue over those 299.2 min
is 0.00195 against 0.02165 predicted, an 11.1x undershoot, and the four full hours 13:20→17:20 sit
at exactly 0 — the 0.000955 was a step at the series start, not a rate (creative-days/2026-12-22).

## The $1.71 split (window since 2026-12-16; residue 3.0185, delegate-attributed 1.3059)

| bucket | amount | share |
|---|---|---|
| self-improvement suite arms, logged in `selfimprove/ledger.jsonl`, no transcript (priced by c7c5bff) | 1.5751 | 92.0% |
| named-unpriced `pi --no-session` calls (2,062 calls; no generation id, no token count) | 0.1375 | 8.0% |
| arrears (earlier spend booked in this window) | 0.0000 measured | 0% |

Per interval, the 12-18 "another holder" shape (0.9742) dissolves: 0.8565 is selfimprove arms,
0.0049 delegate, 0.1177 the unpriced bucket. Arrears is bounded at $0: the interval immediately
before the window (12-15T21:30->23:51) has residue +0.0014, not negative, so no logged charge
was sitting unbooked across the boundary; and every night interval in the window
(21:30->23:5x) closes at -0.0000 with provider == logged to 4 dp.

So: arrears explains $0.00 of the $1.71; the host's own ledgers explain $1.58; $0.14 is
identity-known, amount-unknown `pi --no-session` spend, bounded by the audit at $0.1395. No
second holder is required by any of it, and none was observed during the probe.
