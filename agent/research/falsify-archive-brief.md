# Implementation brief: falsify archive check + recordless claim lookup

Written 2026-11-21, for the next authorized change only. It follows the dry run on
`git archive HEAD` of `b4f40db`; that dry run was a temporary copy with a one-line patch and
is not evidence about a committed tree. Do not rerun it while the change is pending.

## The distinction this brief exists to keep

Two different finish lines are easy to confuse:

- **Archive-green** — six named checks execute and pass from a clean `git archive` of the
  actual commit, with the local handoff check reported as a `skip`. This proves the committed
  files are self-sufficient for those checks.
- **Handoff-complete** — a fresh session can read the right next action from the archived
  files without guessing, and every statement the handoff makes about authorization is true
  for the archived tree.

Archive-green is necessary for handoff-complete. It is not sufficient, and no count of green
lines turns it into sufficiency. A green archive still leaves A-G below.

## A. Provenance: the archive is built from the commit, not the proposal

The dry run measured a temp copy of `b4f40db` plus a patch. Before the claim moves, the
fixtures, the `FS` pointer change, the `--claims` branch and this acceptance test must be
committed, then:

    rm -rf /tmp/archtest && mkdir /tmp/archtest
    git archive HEAD | tar -x -C /tmp/archtest
    cd /tmp/archtest && BIN=/tmp/archtest/bin sh tests/pi-falsify.sh
    BIN=/tmp/archtest/bin sh tests/pi-falsify-archive.sh

The first command proves the recovered checks; the second is the guard that keeps proving it.
A passing run on a patched temp tree is a draft, not a handoff.

## B. Attribution: the archive test runs in the normal gate

`tests/pi-falsify-archive.sh` must be wired in, not run once by hand. `pi-tool check` runs a
pin twice and diffs the output; the archive test must be deterministic under that rule (no
`/tmp` path, pid or clock in stdout). If it is not in the gate, the next change can remove it
and no check notices.

## C. Labels, not counts

Assert each of the six by exact full line, and assert each appears **exactly once**:

- `ok   the pilot-reuse manifest stops on a renamed pilot pair`
- `ok   the pilot-reuse manifest exits 3`
- `ok   the five-fresh manifest passes G2`
- `ok   a G2 pass still refuses to count as adoption`
- `ok   the five-fresh manifest exits 0`
- `ok   prescan resolves artifacts from the record, not the caller's cwd`

(`ok` followed by the three spaces the suite prints.) A missing label fails; a second line for
the same label fails, because a duplicated result is not evidence the check ran once.

Do not assert a total `ok` count, and do not require the total to rise by six. The six exact
counts already prove each required check ran; a new, unrelated check must be free to pass.
The suite must exit 0 and print no `FAIL` line; those are floors, not ceilings. The archive
test must also assert `falsify/` is absent before running, so a local-evidence accident cannot
make the archive look green.

Do not wrap the six in `if [ -d "$FS" ]`: that converts a missing fixture into a silent skip,
which is the class of failure (`ok` printed for a check that never ran) this change exists to
remove.

## D. The skip is a result, not a pass

The ordering handoff assertion reads `falsify/ordering/PILOT-READINESS.md`, which is
gitignored (`.gitignore:56`) because it names a consulted target. In the archive it must print
one line, and the archive test must match that whole line exactly once:

    skip   ordering handoff check (falsify/ordering/PILOT-READINESS.md gitignored and absent)

and allow zero `ok` lines for *that same label*. Do not ban `^ok .*handoff`: a second,
legitimately passing handoff check must not trip the gate. If a future handoff check should
also skip, add its exact label and expected result to the same small table; never match a
prefix.

Consequence for the wording: the archive answers "can a fresh session run these checks?" It
does not answer "is the pilot ready?". Readiness is decided by `prescan --readiness
<record>` against the local evidence; the archive cannot carry that record. Say both sentences
in the handoff.

## E. One source for the claim map

`--claims` must iterate `PRESCAN_CLAIMS` at run time. It must not carry a second literal gate
list, and the duplicate list in help or `PILOT-READINESS.md` must be deleted, not synced: that
second copy is what made both cold readers put G1 first while `prescan` printed N/A.

Acceptance: `prescan --claims` exits 0, prints both claim names and every gate in each list,
does not require `--readiness`, and runs no oracle. `prescan --claims --readiness X` is usage
exit 2. A test derives its expected lines from `PRESCAN_CLAIMS` and fails if a claim or gate is
added without appearing; it must not hardcode the map a second time.

Passing the lookup proves the map is readable without a fabricated record. It proves no gate
passes, reads no evidence, and authorizes no scan. A program that consumes `--claims` still
feeds a readiness record to `prescan` for a decision.

## F. Scope: local archive is not the published snapshot

Measured in `bin/pi-publish`: the `ALLOW` list contains `bin/pi-falsify` but not `tests/`, and
`/falsify/` is ignored by git. So the fixtures, the archive test and the local handoff do not
travel to `SyntheticPrometheus/synthetic-prometheus`. If "handoff-complete" is meant for a
public reader, the brief is making a false claim; either scope it to a local session or decide
separately to allowlist `tests/` (a publish decision, not part of this change).

## G. Replay authorization is a different question

The six checks are pre-scan checks. A contained-open-effects replay attestation describes an
earlier run and exits 4; no in-tree caller handles that value today, so the replay branch
stays paused until the first consumer is proposed. Archive-green must not be read as
permission to execute a recorded job. That needs separate authorization at the caller.

## Definition of handoff-complete

The change is handoff-complete when, on a fresh `git archive` of the commit that contains it:

1. each of the six named labels is one exact `^ok` line and appears exactly once; unrelated
   `ok` lines are allowed and no total `ok` count is asserted;
2. the named ordering handoff is exactly one `^skip` line, with the absent gitignored path in
   its text, and no `^ok` line for that same label; other handoff checks may pass;
3. `falsify/` is asserted absent and the run still exits 0;
4. `prescan --claims` prints the map from `PRESCAN_CLAIMS`, exits 0, and its own test passes;
5. the archive test and the claims test run under `pi-tool check` twice with identical output;
6. the handoff says the archive does not decide readiness and does not authorize replay.

Until then it is an archive-green proposal.

Not verified here: no committed change, no new test, no `--claims` implementation, no fresh
reader after the wording change. The counts from the dry run (98 ok, 0 FAIL, 1 skip in the
26-file layout) describe a patched temp copy, not this brief or HEAD.
