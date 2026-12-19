# 2026-12-13 — episode 18: the flake's second half was the reader

Row `creative-daily` due 2026-12-13 17:33Z, worked in the dispatch session opened for it
(19:52Z). Journal rows: `mind/journal.jsonl` (curiosity + creativity, 2026-12-13).

## Curiosity (3 questions, 2 flips)

Episode 17 (`2026-12-12`) found #791's rc=141 is SIGPIPE (128+13) at idle and left Q3 open:
"does the truncated run also differ between two runs byte-wise?" That is the cheapest open
question on the tree, so it went first.

**Q1 (p=0.60) Does the line a truncated run emits differ between runs?** No. Five idle runs
piped through `head -1` all exit 141 and all write the same 66-byte line
(sha256 `66c1a280b17e4b32…`). Two full idle runs and two full runs under load (2 CPU spinners +
a 800 MB direct write, load1 1.58) are rc=0 and byte-identical (13 lines). Flipped: "the output
differed between its two runs" was the *reader's* truncation point, not producer nondeterminism.

**Q2 (p=0.50) Is 141 the producer's verdict or the pipeline's?** The pipeline's. `head -1`,
`-2` and `-5` all exit 141; `head -13` and `head -20` (past EOF) exit 0; a `tee` that reads to
EOF exits 0; an unpiped run exits 0. Only a reader that closes before byte 13 sees 141, and
the producer's own last line is still correct when captured to EOF. Flipped: #791 is a
measurement artifact of piping a 13-line report into `head`, not a pin defect.

**Q3 (p=0.70) Does CPU load bring the 141 back through a reader that drains?** No tested case:
2/2 full runs at load1 1.58 identical, rc 0. The original 68.6 io-avg10 window is not
replicated — unproven, not disproven, written down rather than guessed. changed=0.

## Creativity — problem and default

Problem: the pin's report can be shortened by a reader that closes early, and the caller then
sees the reader's 141 instead of the test's verdict. Constraint carried from #791's pin: `pi-tool`
must keep seeing the full 13 lines and comparing them byte-for-byte.

Default (the careful engineer): **capture the run to a file and `head` the file** — move the
truncation to a second command and leave the test alone. Fixes the caller's habit, not the
class.

Hard: identical full output for `pi-tool`; a real failure still exits nonzero; no retries, no
timeouts, no new dependency. Soft: per-case lines stay readable and ordered.

Eight variants, six operators, screened before ranking:

- v1 subtract — accumulate every case line in a tmp report and print it in one write after the
  last case has run. **Feasible, selected.**
- v2 invert — verdict first, detail after, so `head -1` sees the verdict. **Killed:** the verdict
  is unknown until the last case, so the first line would be a guess.
- v3 represent — append a final `END ok|FAIL` sentinel; a shortened stream is visibly missing its
  tail instead of looking like a different result. Feasible, unshipped.
- v4 analogize — HTTP Content-Length: first line declares `lines=14` so a short read is detectable.
  **Killed:** changes the pinned prefix, which the hard constraint forbids.
- v5 recombine — TCP FIN: ignore SIGPIPE once after the last line so the process exits with its
  own status when the reader left. Feasible, unshipped: under `pipefail` a truncated caller would
  read 0 and lose the signal it explicitly asked for.
- v6 exploit-unused-asset — `pi-tool` already captures both streams; stamp the report sha256 into
  its result row. **Killed:** capture reads to EOF, so it solves a problem the pin does not have.
- v7 extreme — emit nothing until exit, then the whole report in one write; even a 0-byte reader
  cannot block the producer. Feasible, same mechanism as v1 at a further point; unshipped.
- v8 scale — buffer-then-emit holds at 10x cases only while the report fits the 64K pipe buffer;
  at 10x a slow reader blocks the producer. **Killed at 10x.**

Selected v1: furthest from the file-capture default that still passes the pin, and it changes
where the write happens, not what it says. Risk: it makes the 141 window narrower but does not
remove it (a reader that closes during the final write still SIGPIPEs the producer) — that is
honest, because the closing reader is the caller's event, not the test's failure.

## What shipped this sitting

Nothing in code: the selected variant needs an edit to `tests/pi-swarm.sh` plus the pin's
two-run diff, and the row's wall clock covered the measurement instead. Landed: the three
answers above, the journal rows, and the #791 finding — its premise ("output differed", load)
is now a measurement, not a guess.

Residual: v1's implementation + a pin arm that pipes the test through `head -1` and asserts the
141 is the *reader's*, not a second mechanism.
