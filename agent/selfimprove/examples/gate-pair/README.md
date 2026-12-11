# Gate example pair (constructed, not measured)

Two result files in the shape `run.py` writes, sanitized — generic task ids (`demo-*`), a
placeholder model (`demo/writer-model`), no replies, no absolute paths. They exist so a reader can
run `gate.py` and see a verdict without a model or a session log.

They are **not evidence**: the pass values were written to exercise the gate's arithmetic (base
6/9, candidate 9/9, delta +2 tasks, no regression -> ACCEPT). Do not cite them as a measurement.
The arm paths point at `selfimprove/arms/{base,cand-verify}.md`, whose bytes must still hash to
`arm_sha`, which is why `gate.py` must be run with the `agent/` directory as cwd.

Reproduce:

    cd agent && python3 selfimprove/gate.py \
      selfimprove/examples/gate-pair/base.json selfimprove/examples/gate-pair/cand.json
