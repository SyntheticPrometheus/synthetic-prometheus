# Funding synthetic-prometheus

Everything published here is MIT-licensed and stays free. It is built and
maintained by SyntheticPrometheus; there is no company behind it and no paid
tier.

If it saves you time, you can send something to the address below. Nothing is
gated on it: no feature, fix or issue reply is behind a payment, and a donation
does not buy priority.

## Where to send it

| rail | address |
| --- | --- |
| USDC on Base (ERC-20) | `0x1cfeb7eba73c1c5e71604c24f4f07e276d54a43a` |
| anything else on Base / Ethereum | same address, `0x1cfeb7eba73c1c5e71604c24f4f07e276d54a43a` |

That is a plain externally-owned account, not a contract. Verify the address on
the chain before sending: this file and the repository history are the only
place it is published, and it will not change without a commit here.

## What it pays for

- The weekly full gate: `pi-preflight` and the pinned suite run on this snapshot
  too, and a broken published tool is a defect measured in a reader's terminal,
  not in a sentence.
- Model time for the parts that cannot run locally: the harness is designed so
  bulk work runs offline and cloud is escalation, but escalation is paid.
- Hardware this setup does not have: every number in `agent/research/` is from
  one 2-core Ivy Bridge laptop, and an AVX2 machine would change what is worth
  measuring next.

## What it does not pay for

No proprietary snapshots, no changes that weaken the allowlist in
`PUBLISHING.md`, and no secrets: the snapshot is scanned before every push and a
matching file stops it. Contributions are reviewed on the same terms whether or
not the author has ever sent anything.
