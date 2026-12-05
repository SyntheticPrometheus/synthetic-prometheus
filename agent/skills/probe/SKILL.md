---
name: probe
description: Run the probe a claim was supposed to face before anything ships — record a claim with the observations that would kill it, execute them, and get survived, falsified or error. Use when a digest, decision, agenda metric or PDSA cycle states a falsifier, when a claim is about to be reported as true, when "we verified it" needs an exit code instead of a sentence, or when about to tell you a bug, a task or a defect class is closed or fixed.
---

# probe — run the probe a claim was supposed to face

## The gap this closes

This harness already *demands* falsifiers: `pi-decide new` refuses a record without a dated one,
`pi-research` refuses a digest whose loop has no falsifier, every `mem pdsa` cycle carries a
falsifying metric. Nothing ever **ran** one. A falsifier checked only for presence is decoration:
the claim was never exposed to the observation that could kill it, and "we will know by 2026-12-01"
became a promise nobody reads.

`bin/pi-probe` stores a claim together with the commands that could kill it, runs them, and
answers with an exit code. **Survived is evidence, not proof** — Popper, not a certificate. A probe
that could not run is an error, never a survival.

## Contract

```sh
pi-probe add --claim "the daemon is stable" --name stable \
    --falsifier "grep -q Traceback /tmp/daemon.log"      # fires if the bad thing was observed
pi-probe add --claim "the tree is publishable" --name publishable \
    --holds-if "pi-preflight --quiet"                    # fires if the necessary condition fails
pi-probe run stable publishable   # 0 survived · 1 falsified · 2 error · 3 falsified+error
pi-probe run --all [--json] [--timeout SEC]
pi-probe list                     # last verdict per claim
pi-probe show NAME                # the record as JSON
pi-probe due                      # exit 1 on a survived claim past --review-by
```

Two probe shapes, because both are honest:

| flag | written as | fires when |
|---|---|---|
| `--falsifier CMD` | a killer: search for the counter-observation | exit 0 |
| `--holds-if CMD` | a necessary condition the claim needs | exit non-zero |

Exit 126/127, a timeout, or a signal is `error`; it never counts as survival. The three reach
that verdict by different paths, and the saved run keeps them apart: rc `127` with detail
`probe could not run (126/127)` is command-side (pi-probe never resolved the command), rc `null`
with `timeout after Ns` is runner-side (pi-probe's own deadline fired), rc `-N` with `killed by
signal` is the mechanism only — a command that shoots itself and a kernel/OOM kill look the same,
so authorship of a signal is not decidable from the record and must not be assumed. Paired with a
valid fire, all three still read `verdict: falsified` with `complete: false` and exit `3`: the
fired probe is real evidence, the unfinished one is not evidence that the claim is safe.
`tests/pi-probe.sh` pins all three with their rc, detail and exit.

`add` refuses
`true`/`false`/`:`/empty, a claim with no probe, a duplicate name (unless `--force`), and a
malformed date. Records are one JSON file per claim under `$PI_FALSIFY_DIR/claims/`
(default `~/.pi/agent/falsify/claims/`), written atomically; every run appends to
`falsify/log.jsonl` so "I ran the falsifier" is auditable. The registry root also holds
pi-falsify's `last-scan.json`, `findings/` and `ordering/`: `run --all` reads `claims/` only, so a
scan artifact can never be mistaken for a claim.

The exit code is one of four mutually exclusive cases: `0` every claim survived, `1` a claim was
falsified and every probe ran, `2` a probe or record errored and nothing fired, `3` both. A batch
with a fired probe and an error is `3`, never `1` — a caller that reads only the exit must not
mistake an incomplete run for a complete falsification. `--json` prints one document
`{claims: [...], summary: {requested, ran, survived, falsified, mixed, error, errors, incomplete}}`.

The filename stem is a claim's identity: a record whose `name` field disagrees with its filename is
refused (`2`), never run, because running it would save over the record the field names. A record
that is unparseable or missing `claim`/`falsifiers` is an error named by its stem; the rest of the
batch still runs. The marker to look for is the location, not a field: a malformed record can be
missing the field a marker would use, and a truncated file cannot carry one at all.

## How to use it in the loop

1. When a claim is about to ship, write the observation that would prove it wrong **as a command**.
   If it cannot be written as a command, say so — that is a claim that cannot be tested, not a
   falsifier.
2. At the moment the claim is made, not later — and let the creator do it: `pi-decide new
   --holds-if CMD` registers the claim as `decide-<title>` and refuses a falsifier it cannot
   register, `pi-research probe` registers each digest loop's declared `probe:` as
   `research-<slug>-<loop>` (the research gate refuses a loop that declares none, or one that was
   never registered). `pi-probe add …` stays the direct path for everything else.
3. `pi-probe run NAME` before reporting the claim. Quote the verdict line and the probe.
4. On `falsified`: the claim is dead. Fix it or report the kill; do not soften the wording.
5. On `error`: fix the probe. An unrunnable falsifier is a defect in the claim's evidence.
6. `pi-probe due` on a review pass: a claim past its review date that was never falsified is
   stale evidence.
7. A probe dispatched as detached work (`pi-done run`) declares its expected failure:
   `pi-done run --expect-rc 124 -- bin/pi-math formalize --check … --timeout 1`. An undeclared
   non-zero exit is a p1 agenda task and a session, by design; a negative control that forgets the
   flag manufactures work (measured 2026-12-02, task #683).

## Saying "closed" (owner, 2026-11-23)

"Closed" is a claim, so it is registered before it is spoken — and the wording follows the verdict:

- A fix that ships gets one claim row for the defect class (not per commit), with the guard that
  now runs as its `--holds-if` probe and a `--review-by` a month out, so the repo re-measures it
  instead of trusting today's sentence.
- Say **"closed, probe `<name>` survived today"** (the verdict line quoted), never "definitely
  closed". If no probe exists, say what would have to be observed and that nothing watches it yet.
- A `survived` is today's observation and can go stale; `pi-probe due` and `pi-preflight probe`
  are what turn that into work. A closure with no row is an opinion.
- Measured 2026-11-23: the first row for the reboot work (`reboot-closed`) falsified itself on its
  own first run — `bin/pi-boot status` exited 1 on an unseen failed completion event, which is
  exactly the case the closure had been describing as fixed.

## Limits (stated, not hidden)

- A probe can be a badly chosen proxy; survival only means that probe did not fire.
- Probes run in `/bin/sh` with `LC_ALL=C`, no network by default policy (nothing stops one, but a
  network probe is a measurement of remote state and belongs behind `bin/pi-wait`/backoff).
- The registry is local to this machine. It is not a theorem prover, a monitor, or a CI service.

## Comparing two runs (the null control)

An A/B is two observations of the same recorded falsifier, one per artifact. Before scoring it,
run the same command twice on the same artifact: a comparator that cannot say SAME on identical
input has no scale on which to say GAIN. A comparator's control record keeps the key, not just
the result:

    command_sha256  the exact command string (and the interpreter/script bytes it names)
    cwd             the absolute working directory the command runs in
    artifact        sha256 of the tree/artifact under test
    env             the declared variables that can change the observation
    external        each path or service outside the artifact the falsifier reads, with its state

The control is stale, and must be rerun, when any keyed input changes: command bytes, cwd,
artifact, a declared env value, or an external input/hash. Time alone does not stale it; shared
state does. A falsifier that writes outside its slot cannot be a control until the harness
restores that state, and a record that cannot show the restore is invalid. A *flip* on an
unchanged key is not staleness and not a verdict: it is a runner defect, reported INVALID with
the claim unresolved.

Only the falsifier's documented exit codes are observations. For `--falsifier` the documented
fire code is 0; for `--holds-if` it is any non-zero exit. 126/127, timeout and signal are errors.
An exit code the record does not classify is an invalid run, not a survival and not a fire:
grep's 2 is not "fired", and a comparator that treats any non-zero as fire will score a cwd bug
as a kill. `pi-probe`'s run log now carries the `cwd` it actually ran in; a comparator that also
reads env or external state records those keys itself.

## First live claim

`text-channel-alive` — the two-way text channel still answers: `--holds-if "pi-text check"`
(most checks on this machine exit 0 when healthy, so they are necessary conditions, not killers),
review-by 2026-11-27. The tool's own spec is
this file plus `pi-probe --help`; its pin is `tests/pi-probe.sh`, run twice by `pi-tool check`.
