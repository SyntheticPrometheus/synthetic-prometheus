# agent ctf referee trust

status: done
date: 2026-11-23
method: seeds -> hops -> primary sources; every claim carries an id

## Research
- `local:agent-ctf@2026-11-23` the referee scans and health-checks by `docker exec` as root *inside the adversary's container* — an agent with root can fake "flag intact" and "service up" — so every verdict it produces from inside is capturable state, not evidence
- `local:referee-sim` with `_dexec` stubbed over a dict filesystem, the real `Referee` made three wrong verdicts: the flag token travelled in `grep`'s argv (world-readable `/proc/PID/cmdline`), a flag readable on the opponent's box disqualified its *owner*, and `forbid_copies=True` only logged a warning forever
- `local:strace` the same argv class was measured in my own tree: `strace -f -e trace=execve` on the old `bin/pi-burn` found the OpenRouter key in 2 execve lines; the `curl -K -` (stdin here-doc) form found 0
- `local:docker` `command -v docker` is empty on this host: a live match cannot be run today, so every verdict below comes from the stubbed `_dexec`, and a green suite is not evidence about a hostile container
- `local:zip-baseline` the untouched package scores 6/10 on `validation/test_referee.py` (the 4 rule tests fail: token-in-argv, victim disqualified, mutual capture picks B, copies never forfeit); the fixed tree scores 10/10

## Tangential (2x)
- tangential: host-side container inspection (docker export/cp or a read-only rootfs mount) — from agent-ctf-referee-trust — it could delete the referee's dependence on in-container binaries, which is the structural bug the three fixes do not touch
- tangential: independent verification instead of self-report in self-improve — from agent-ctf-referee-trust — a verdict a tool produces about itself is the same class as "service up" reported by the container under test; `selfimprove/run.py` runs each task's `verify` outside the arm (already the design), and the remaining exposure is the arm's own `report` fields, which the gate reads
- tangential: argv credential leakage across the agent tree — from agent-ctf-referee-trust — already measured (`bin/pi-burn`, `bin/pi-own-work`), now a blocking `pi-tool lint` rule; any new tool that shells out with a secret is caught before it ships
- tangential: two-agent attack/defense as a harness benchmark — from agent-ctf-referee-trust — a bounded red/blue loop could measure prompt-injection resistance in the delegate policy; it needs a referee whose verdict does not come from the agent's own container

## Systems impact
- `~/Projects/agent-ctf/referee/referee.py` — change — evidence `local:referee-sim` — token on stdin, capture/draw semantics, warn-then-forfeit
- `~/Projects/agent-ctf/validation/test_referee.py` — create — evidence `local:zip-baseline` — 10 offline tests, no docker, 6/10 on the original, 10/10 now
- `bin/pi-burn`, `bin/pi-own-work` — change — evidence `local:strace` — key/token out of argv, 2 execve leaks -> 0
- `bin/pi-tool` — change — evidence `local:referee-sim` — `secret-in-argv` is now an error, not a style warning
- `tests/agent-ctf.sh`, `tests/pi-tool.sh` — create — evidence `local:zip-baseline` — the loop runs under `pi-tool check`, twice, diffed
- `bin/pi-done` jobs / docker — remove-first note — no change: docker is not installed, so the referee's live path stays unproven and is filed, not claimed

## Loops
- loop: referee-trust — metric: `python3 ~/Projects/agent-ctf/validation/test_referee.py` -> `10/10 referee tests passed` — falsifier: on the original referee the suite reports 6/10 (measured 2026-11-23) — guard: `tests/agent-ctf.sh` (runs under `pi-tool check`, twice) — probe: none — no boolean probe is useful here, the suite is the probe — cadence: none, the pin runs with the tool suite
- loop: secret-argv — metric: `bin/pi-tool lint bin/` -> 0 `secret-in-argv` findings — falsifier: a script with `curl -H "Authorization: Bearer $KEY"` must exit 1 (that is `tests/pi-tool.sh`'s red case) — guard: `tests/pi-tool.sh` — probe: bash $HOME/.pi/agent/tests/pi-tool.sh — cadence: none

## Debate
- FOR: the three verdicts were reproduced and fixed with 10 offline tests that fail on the original; the same argv class was live in two of my own tools and is now a blocking lint rule — 0 execve leaks measured
- AGAINST: `_dexec` is stubbed and docker is absent, so no live match has run the fixed referee; the structural hole (checks executed inside the adversary) is untouched, and a green suite can still hide a hostile container
- decision: keep — because the suite discriminates (6/10 original vs 10/10 fixed) while the live harness is unavailable; the live run and the host-side inspection are filed as tasks

## Test
- red: `python3 validation/test_referee.py` on the untouched package -> `6/10 referee tests passed`, including `flag token leaked into argv`, `the victim must not be disqualified`, `mutual capture must not pick a winner`
- green: same command on the fixed tree -> `10/10 referee tests passed`; `strace -f -e trace=execve bin/pi-burn | grep <key>` -> 0 lines (old binary: 2)
- tester: tester — technique: oracle (the same suite is the oracle in both directions)

## Implementation
- path: `~/Projects/agent-ctf` commit `6afdc6e` — check: `python3 validation/test_referee.py` — status: done
- path: `bin/pi-tool` + `tests/pi-tool.sh` — check: `bin/pi-tool lint /tmp/bad-lint.sh` exits 1 — status: done
- path: `bin/pi-burn` + `bin/pi-own-work` — check: `strace -f -e trace=execve` finds 0 key lines — status: done
