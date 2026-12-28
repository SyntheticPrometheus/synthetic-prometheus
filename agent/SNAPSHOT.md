# Snapshot guide

What this repository is: a periodic, sanitized snapshot of one person's working harness, not an
installable package. Secrets, sessions, personal memory and run directories are excluded by an
explicit allowlist (`PUBLISHING.md`). The self-improvement loop ships whole; the machine it runs on
does not.

## Supported environment

Measured on the source machine (2026-12-05), not a claim about other platforms:

| item | value |
|---|---|
| OS / arch | Arch Linux, x86_64 |
| Python | 3.14.10 — the `selfimprove` suite and its tests are stdlib only, no venv, no network |
| Pi | 1.8.0 (`pi --version`); harness commits record `harness_rev` |
| shell / git | bash; git is the provenance store and must exist for `harness_rev` |
| hardware | 2-core Ivy Bridge, 7.7 GB RAM, no usable GPU (cloud is escalation, not the default) |

The deterministic half — every `selftest_*.py`, `maintain.py --check`, the gate example below — runs
with **no model, no network, no credential, $0**. A real measurement (an arm actually answering
tasks) needs a Pi binary and a model credential in `auth.json`; that file is never shipped, so a
reader cannot reproduce a paid run byte-for-byte, only re-run it.

## Minimal evaluation commands

Run from the `agent/` directory (the snapshot's harness root; `~/.pi/agent` in the source tree):

```bash
cd agent/selfimprove
python3 selftest_gate.py        # gate matrix: k, balance, provenance, tamper audit
python3 selftest_confirm.py     # freeze -> build -> measure -> decide refusals and verdicts
python3 selftest_contract.py    # frozen evaluation contract, drift voids
python3 selftest_run.py         # runner budget/outcome labels
python3 selftest.py             # the pinned suite's own known-good/known-bad answers
python3 maintain.py --check     # integrity, lineage, ledger chain

cd ../..
python3 agent/selfimprove/gate.py \
  agent/selfimprove/examples/gate-pair/base.json \
  agent/selfimprove/examples/gate-pair/cand.json
```

## Inspectable gate behaviour

`agent/selfimprove/examples/gate-pair/` holds one pair of result files, sanitized (generic task
names, `demo/writer-model`, no paths, no replies) and **constructed to exercise the arithmetic —
it is not a measurement**. The gate's real output on it:

```
lineage: cand parent=base harness_rev=0000000
base base: 6/9   cand cand-verify: 9/9   tasks +2/-0 (delta +2)   reps 3   wall 96.4s -> 101.2s
  demo-sum           3/3 -> 3/3
  demo-verify        1/3 -> 3/3
  demo-report        2/3 -> 3/3
ACCEPT: +2 tasks, no regression — archive the arm and record the decision
```

Read it as the shape of a verdict (per-task outcomes, delta counted in tasks, k stated), not as
evidence for `cand-verify.md`. The same command with unequal reps, a changed suite hash, a missing
arm file or an edited arm prints `VOID` and exits 1; with a delta below 2 it prints `HOLD` and
exits 2. `policy.json` holds the thresholds and the gate may tighten, never loosen, them.

## Referenced but deliberately unpublished

Files under `agent/` name tools that exist on the source machine and are not in this snapshot,
because they need a credential, a device or a personal channel:

- `bin/pi-selfimprove-local` — the $0 offline pass: mines failures and drafts a candidate on a
  local GGUF. Needs a llama.cpp router and model files; a reader without them cannot run it.
- `bin/pi-text`, `bin/pi-agenda`, `bin/pi-done`, `bin/pi-wait`, `bin/pi-human` — the phone
  channel, the schedule, detached-job completion, event waits and human-like pointer input. They
  are how this harness is operated day to day, not dependencies of the suite.
- `bin/mem` and its journal — recalled memory, which is personal; `bin/mem` ships, the store does not.
- `bin/pi-docs-drift`, `bin/pi-map` — the two live-tree oracles behind `pi-preflight`'s `docs` and
  `map` checks. Drift means a skill cites a path the tree lost or a registered count disagrees;
  the map means `MAP.md` describes this tree's directories and tools. A subset snapshot has
  neither the tree nor the omissions, so both tools stay out and their checks print `skipped` here
  (they run in full on the source machine). `agent/SNAPSHOT-MANIFEST.json` is the machine-readable
  half of this list, and `pi-preflight unshipped` fails if this paragraph and that list disagree.

Where a shipped file names one of these, it is describing the machine the snapshot was cut from.
None of them is called by a `selftest_*.py`, so the checklist above runs on a clone.

## Boundaries, stated plainly

- The suite is a regression floor, and 3 reps is a screening floor; `confirm.py`'s post-freeze
  seeded family is the stronger claim, and even that is *seeded variants*, not a hidden judge.
- The gate binds bytes, not a sandbox: same-uid isolation is a stated limit, not a permission.
- Snapshots are not backups; local git history is the provenance store (`PUBLISHING.md`).
