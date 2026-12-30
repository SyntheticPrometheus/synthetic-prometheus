### Archives

Older entries, rotated out so this file stays readable and publishable (`bin/pi-incidents rotate`):

- `incidents/INC-007-100.md` — INC-7 to INC-100, 95 entries
- `incidents/INC-101-118.md` — INC-101 to INC-118, 19 entries

### Archives

Older entries, rotated out so this file stays readable and publishable (`bin/pi-incidents rotate`):

- `incidents/INC-007-100.md` — INC-7 to INC-100, 95 entries
- `incidents/INC-101-145.md` — INC-101 to INC-145, 48 entries

## INC-146 — a 57-h suspend was charged as agenda lateness, and the suspend clock failed open (2026-12-10, task #782)

- **What**: this host suspended with the lid closed 2026-12-07 13:27 EST and woke 2026-12-09 22:07
  EST (56.8 h). No timer can fire while the kernel is asleep, so every short agenda row held one
  56-h gap. `pi-cadence` spent that time as lateness and the 22:10 tick filed a p1 (`cadence:
  WORST due-dispatch 2.4d vs 10.0m`) against rows that had not missed a slot. The boot list does
  not see suspend: the kernel never rebooted, so no boot gap exists. Commit `4640760` (audit,
  22:21 EST) added `sleep_windows()` over `_COMM=systemd-sleep` and the live row went to 0 fail.
- **Cause, second half**: `sleep_windows()` returned `[]` when journalctl could not be read
  (missing, exit != 0, 30 s timeout). An empty list reads as "no suspends", so the same 56.8 h
  charged as lateness — a blind clock indistinguishable from a quiet one, the exact defect task
  #548 removed from the boot path. The first post-wake run raced journald and printed the 28.5 h
  FAIL while the same command read clean five minutes later.
- **Guard, and it runs**: `sleep_windows()` returns `None` on an unreadable journal (and `[]` only
  on a successful empty read); `main()` treats `None` like an unreadable boot list — prints
  `UNMEASURED — suspend log unreadable`, judges no row, exits 0. `tests/pi-cadence.sh` pins both
  halves against a fabricated 56.8 h journal the boot list cannot see: an explicit empty
  `--sleeps` still charges it (exit 1, `WORST row`, the defect), the same journal with no
  readable journalctl is `UNMEASURED` (exit 0, no FAIL/WORST, stderr names the clock).
- **Measured after**: `pi-cadence --quiet` = 0 fail / 59 exec rows, exit 0; `--self-test` ok;
  `tests/pi-cadence.sh` 28/28 ok (0 FAIL); `pi-tool check pi-cadence` ok (also normalised the temp-path
  warning the two `--sleeps` calls leaked, which made the pin diff between runs).
- **Lives in**: `bin/pi-cadence` (`sleep_windows`, `main`), `tests/pi-cadence.sh`, this incident.

## INC-147 — the instrument registry dated a prebuilt while the router answered from the distro build (2026-12-10, task #785)

- **What happened**: the weekly `instruments` row went stale — `llama.cpp local 12925 upstream 13132`,
  behind by 207 against a grace of 40. The registry's `local` was `~/.local/opt/llama-b12925/llama-cli`,
  but `llama-router.service` ran `/usr/bin/llama-server` — pacman's build **12359**, 773 behind upstream
  and measured by nothing. So `pi-instrument verdict` could clear a capability claim against b13132 while
  every answer out of `127.0.0.1:9931/v1/chat/completions` came from b12359: INC-126 rebuilt one layer
  down, where the registry and the process had quietly stopped being the same instrument.
- **Cause**: `local` was a path chosen when the registry was written (2026-12-02) and the router's
  `ExecStart` was chosen earlier still (2026-11-16); nothing connected "the instrument" to "the process
  answering", and the registry's upgrade note ("point bin/pi-rail / the llama router at it") was prose
  that no check read. The check could only ever say fresh about a binary nobody called.
- **Fix applied**: fetched `llama-b13132-bin-ubuntu-x64.tar.gz` (23,861,853 B) into `~/.local/opt/llama-b13132`
  (verified `llama-cli --version` → `build 13132, commit 756aea708`, and a Qwen3-0.6B generation), symlinked
  `~/.local/opt/llama -> llama-b13132`, and added
  `~/.config/systemd/user/llama-router.service.d/10-upstream.conf` (`LD_LIBRARY_PATH` + `ExecStart=` the
  prebuilt, same args). Router restarted; `/props` → `b13132-756aea708`, `/v1/chat/completions` answered
  `ok` through `qwen2.5-1.5b-instruct-q4_k_m` (36 prompt / 2 completion tokens, 20.6 tok/s prompt).
  Registry `llama.cpp.local` now names the b13132 build; `pi-instrument check --all` → `fresh local 13132
  upstream 13132`, exit 0. b12925 is left on disk as the rollback.
- **Guard, and it runs**: a registry entry may carry `runs`, a command that prints the version of the
  binary *answering right now*; a `runs` that parses and differs from `local` is `mismatch` (exit 1, the
  running build named), and `runs` printing `none` contradicts nothing (nothing is answering).
  `llama.cpp` carries `pgrep -x llama-server` → `readlink /proc/PID/exe --version`. `tests/pi-instrument.sh`
  gained two assertions (mismatch is rc 1 and names 12359; `runs: none` is fresh) — 10/10 ok.
- **Second defect, found when the task was finally worked (2026-12-10 18:2x UTC)**: the failure was
  recorded, but its *measurement* was not. `pi-agenda`'s `run_exec` kept `lines[-1]` as a row's detail,
  and `pi-instrument check` printed its table (`stale llama.cpp local 12925 upstream 13132`) first and
  its upgrade note second — so the p1 title, the phone text and `agenda/DUE.md` all read
  `instruments failed: behind by 207 — the verdict is about the instrument. curl -L …`: a distance
  with no name and no version, and any session picking it up had to re-run the check to learn what
  was behind what. The instrument that reports a stale instrument was itself dated blind.
- **Guard, and it runs**: a failure record keeps both ends of a tool's output — `run_exec` now composes
  `head | tail` when the first and last lines differ (the head is where the numbers are, the tail where
  the conclusion is), and `pi-instrument` prints a self-contained last line per non-fresh row
  (`STALE lagging local 12359 upstream 12926 — behind by 567 (grace 0), …`), because `lines[-1]` is what
  a `check`-style tool's consumer files. `tests/pi-agenda.sh` fails if a two-line failing row's task title
  lacks the head line's `local`/`upstream`/`behind by`; `tests/pi-instrument.sh` fails if a stale check's
  last line lacks name, both versions or the distance. Both suites 0 FAIL; `pi-tool check pi-instrument`
  and `pi-tool check pi-agenda` ok (each run twice and diffed).
- **Class rule**: an instrument is the binary that answers, not the path in a config file; date the
  process, not the label. A "fresh" that describes something no caller executes is a false negative on
  the exact question the check exists for. And a failure that drops its own measurement is the same
  false negative one layer up: the record must carry what was compared, not just the verdict on it.
- **Lives in**: `bin/pi-instrument` (`assess`, `cmd_check`), `tests/pi-instrument.sh`,
  `techwatch/instruments.json` (`runs`), `~/.config/systemd/user/llama-router.service.d/10-upstream.conf`,
  `AGENTS.md` (the instrument bullet).

## INC-148 — a 57-h suspend was reported as a stopped local producer (2026-12-10, task #788)

- **What happened**: `local-shift-drift` failed at 2026-12-09 22:36 EST with "REGRESSED: no local
  request for 71 hours (last 2026-12-06 23:30:59): the producer is stopped, not tapering". The box
  had suspended 2026-12-07 13:27 and woken 2026-12-09 22:07 (**56.7 h**, INC-146's window), so 56.7
  of those 71 h were hours in which no local request could physically be served. The producer
  resumed on its own 17 min later (21 requests 22:53-23:53).
- **Cause**: the silence arm in `bin/pi-model-share --check` measured wall-clock age only. The
  agenda already knew (INC-146) that a suspended host is not a late host, and `bin/pi-cadence`
  subtracts `systemd-sleep` windows, but the drift guard was never taught the same fact: one
  instrument, two definitions of "asleep".
- **Fix applied**: `sleep_windows()` / `asleep_seconds()` in `pi-model-share`, the same
  `_COMM=systemd-sleep` JSON records `pi-cadence` uses; the tripwire is now 48 **awake** hours.
  An unreadable suspend log returns None and the silence arm refuses to judge (INC-146's rule —
  a failed clock read is not an empty clock). Measured on the real journal: the 71 h span is
  **56.7 h asleep / 14.3 h awake**, so the replayed Dec 9 verdict is now a note, exit 0.
- **Guard, and it runs**: `tests/pi-model-share.sh` gained four cases with a fabricated journald
  export — 100 h silence with 80 h asleep exits 0; the same with only 10 h asleep exits 1 and
  says "awake hours"; a sleep-explained 3-day rate drop does not reach the rate gate; a missing
  export exits 0 saying the clock is blind. 63/63 ok, `pi-tool check pi-model-share` ok (twice).
- **Class rule**: a producer cannot be called stopped across time the host spent suspended. Any
  wall-clock silence tripwire owes the suspend clock the same subtraction the agenda already makes.
- **Lives in**: `bin/pi-model-share` (`sleep_windows`, `asleep_seconds`, `check`),
  `tests/pi-model-share.sh`, this incident.

## INC-149 — the openbox e2e failed on a chord the desktop had not claimed (2026-12-10, task #789)

- **What happened**: `pergola-e2e-openbox` failed with "turning tags off damaged the plan:
  Ctrl+Alt+Space everything Ctrl+Alt+Up zoom-out Ctrl+Alt+Down zoom-in" (248 passed, 1 failed).
  A rerun was 249/0, so the suite was flaky, not broken. The test asserted that the literal
  `Super+Left` and `dock left` chords survive `tags:false`; the daemon binds `Super+Left` for
  `neighbour?dir=left` only when openbox already owns `Ctrl+Alt+Left`. When pergola's reload ran
  before openbox's grab, every command was still bound but on the primary `Ctrl+Alt` chords, and
  the fixed-chord grep read that as damage.
- **Cause**: the assertion over-specified the chord instead of the command set. Which candidate
  binds is a function of the desktop's grab state, and the e2e raced that state.
- **Fix applied**: `scripts/e2e.sh` snapshots the plan's commands (`awk '{$1=""; sub(/^ /,"")}'`,
  tag commands filtered) before `tags:false` and compares the sorted command set after; a dropped
  command fails with a diff, a changed chord does not. Verified: 251 passed, 0 failed under
  openbox; a synthetic dropped-command case is detected and a chord-only change passes.
- **Class rule**: an assertion about a fallback chord measures the desktop's timing, not the
  product; assert the command, not the chord it happened to land on.
- **Lives in**: `Projects/pergola/scripts/e2e.sh` (section 15), this incident.

## INC-150 — cadence paged on two caught-up slots, and its WORST line read as lateness (2026-12-10, task #794)

- **What happened**: `cadence-measure` failed at 08:40Z on "cadence: WORST vt-guard 10.4m vs 10.0m".
  The row had not missed its rate: 36 armed intervals, mean 10.38m against 10.0m (1.04x, inside the
  1.2x bar). The verdict was SKIP on 2 of 33 slots — the 2% allowance over the 5.5 h armed span left
  by the 56.8 h suspend is one slot, and the tick catching up after the wake missed two.
- **Cause**: two defects in one line. The coverage check had no absolute floor, so 2 slots over 33
  failed although the mean carried the same lateness and passed. And `report()` printed WORST as
  "mean vs cadence" for every non-dead verdict, so a SKIP read as a lateness failure under the bar —
  which is the only detail the agenda task keeps.
- **Fix applied**: `SKIP_FLOOR = 2` (more than two missing slots is a pattern; the 13/116 case still
  fails), WORST names the verdict ("skip 12/142 slots (mean 10.9m vs 10.0m)") and a FAIL adds its
  ratio. Self-test case `skip2_after_wake`, two shell checks in `tests/pi-cadence.sh`. Verified:
  30/30 shell checks, `pi-tool check pi-cadence` twice, live run 0 fail twice; replaying the journal
  at the filing epoch (1796892044.65) now reads vt-guard PASS (was SKIP).
- **Class rule**: the summary line is the evidence the next reader has — it must name the verdict
  that failed, and a coverage verdict needs a floor above one slot so slot-grid rounding after an
  interruption cannot page.
- **Lives in**: `bin/pi-cadence` (`SKIP_FLOOR`, `report`), `tests/pi-cadence.sh`, this incident.

## INC-151 — a suite timed on a busy CPU filed a task to gut five healthy pins (2026-12-10, task #790)

- **What happened**: `pi-tool --selftest`'s last full check recorded `total_s: 2298` for 87 pins,
  with errclass at 294 s and pi-text at 269 s; the agenda filed task #790 to trim the five slowest
  to a ≤840 s suite. Re-measured on an idle box the same five pins take 26/14/53/40/10 s — 143 s per
  pass, 286 s for both — and each `tests/*.sh` was green. `events/done.jsonl` shows a
  `local-selfimprove` job (775 s of local GGUF on this 2-core box) and an `agent-ctf` bench running
  across the whole 04:15Z measurement: the number measured the load, not the pins.
- **Cause**: `record()` wrote a wall-clock total as if it were a property of the suite. On a shared
  CPU it is a property of the machine's other tenants, and the derived budget and the trim task both
  key on it — so three concurrent jobs became five deletions.
- **Fix applied**: every check run carries its own ruler — `calibrate()` times a fixed CPU loop and
  the state keeps the reference one (`ref_calib_ms`). A run past `LOAD_SLOW = 1.5×` the reference is
  stored as `contaminated` with a normalized total, cannot raise or lower the consumer budget, and
  `check` prints the ratio and says to re-measure idle before trimming; two contaminated runs that
  agree within 10% adopt their own ruler, so a permanently slower box still converges. `TRIM_AT`
  (the target this task named, 840 s) was itself read off the contaminated total, so it is now
  derived: at 1440 s `budget_for()` reaches its 3000 s cap and a bigger suite would time out inside
  a green gate. Selftest covers the ruler, normalization, the budget refusal, the agreement rule and
  that tripwire.
- **Measured (task #796)**: the first clean full run under the ruler — 88 pins, 1279.2 s, ruler
  82.6 ms against an 82.6 ms reference, load 0.73, its five slowest recorded ok. Re-timed idle
  today, its two slowest reproduce within 8 % per pass (pi-percolate 51.6 s vs 52.3 s; agent-ctf
  49.0 s vs 53.2 s), and the five pins #790 named to delete total 454 s of the 1279 s for both
  runs. The suite is a 1279 s suite; the 840 s target was a third of a number that measured three
  concurrent jobs. The state could not say whether that run was green — it stored a total and a
  ruler but no failure count — so `record()` now carries `failed` and the check line prints it; a
  number written by a red run no longer reads like a clean one.
- **Class rule**: a duration is a measurement of a machine at a moment; before acting on one, check
  what else was running and re-measure idle. Timing state carries its instrument, not just its number.
- **Lives in**: `bin/pi-tool` (`calibrate`, `record`, `TRIM_AT`, selftest), `events/tool-check.json`,
  this incident.

## INC-152 — `0 fail` hid a 57-h wall-clock outage, and a sleep could pair across a reboot (2026-12-10, task #795)

- **What happened**: after the 56.8 h suspend of 2026-12-07 13:27 -> 12-09 22:07, `bin/pi-cadence`
  subtracted the sleep and printed `0 fail / 59 exec rows` while `publish-watch` was genuinely
  blocked for the whole window. The #787 audit's debator attacked the fix and the FLIP was that host
  availability and scheduler rate were conflated: every row that lost slots to the suspend was
  laundered into PASS, so the one number a reader trusts said nothing happened.
- **Cause, second half**: `sleep_windows()` paired `"Performing sleep operation"` with the next
  `"returned from sleep operation"` without comparing `_BOOT_ID`. A box that died asleep and booted
  again produced a window spanning the reboot, double-counting downtime the boot list already owns
  and ending it at a timestamp in a different boot.
- **Fix applied**: a distinct `SUSPEND` verdict (exit 0, never a FAIL) counts and prints the
  wall-clock slots the host was asleep for, so the footer reads `N suspend` beside `N fail` and the
  suspend cannot pass as clean; `sleep_windows()` closes a sleep only inside the boot it started in
  and drops the orphan (the boot gap owns that time); `gaps()` drops any interval that touches
  unarmed time instead of measuring a fragment (the fragment is what inflated `dense`); `dense`
  needs `--min-n` intervals and at least one owed slot; `DEAD` measures armed silence. Live after
  the change: `0 fail / 59 rows · 29 suspend · 9 dense` (the debator's FLIP bar was <=10 dense).
- **Guard, and it runs**: `bin/pi-cadence --self-test` gained `suspend57h` -> SUSPEND,
  `suspend_real_miss` -> FAIL (a suspend does not launder awake lateness), `suspend_n_a` -> SUSPEND
  (availability outranks n/a's silence), and `sleep_boot_pairing` (same boot pairs, cross-boot and
  orphan do not); `tests/pi-cadence.sh` pins the footer line, the no-FAIL assertion, and the
  cross-boot journal through `--sleep-journal`. Tester panel: boundaries + state lenses, with a
  `--plan` handover (the reason #787's panel never ran).
- **Lives in**: `bin/pi-cadence` (`sleep_windows`, `gaps`, `verdict_for`, `report`),
  `tests/pi-cadence.sh`, this incident.

## INC-153 — a deliberate stop was written as UNKNOWN, so it blocked preflight and bought a session (2026-12-10, task #800)

- **What happened**: job `j55872103` (publish #237) was stopped on purpose at 15:30Z. `judge()`
  correctly returned `ok: null, cancelled: true` with a reason ending "`pi-done check` does not raise
  it". The ledger row written by `cmd_notify` had **no `cancelled` key** — the verdict flag was never
  copied into the event — so `cmd_check` read it as a blocking UNKNOWN. Publish's preflight failed on
  it (`FAIL completions UNSEEN … j55872103`), the `job-done` row filed p1 task #800 and the task loop
  opened a session to read an event that had already said it needed no reading. The row's own reason
  contradicted the check that raised it.
- **Cause**: the event dict was built inline in `cmd_notify`; `judge()`'s `cancelled` was dropped at
  that boundary. `bin/pi-done --selftest` pinned `cancelled` on the *judge* side (T10/T10b) and
  hand-built `cancelled: True` on the *check* side, so both ends passed while the wire between them
  was missing — the same shape as INC-65 (probe tested the wrong instrument).
- **Fix applied**: the row is built by one function, `_event(job, v, spec)`, which carries
  `cancelled`; `_is_cancelled()` also reads the reason for rows already on disk without the flag
  (`ok is None` and reason starts "stopped by the manager"), so the existing ledger stops blocking
  without a rewrite of history.
- **Guard, and it runs**: `bin/pi-done --selftest` builds a row through `_event` and asserts the flag
  survives and `cmd_check` returns 0 with `CANCELLED` and no `UNSEEN`; a second case covers the
  legacy reason-only row. `bin/pi-tool check pi-done` runs the selftest twice and diffs (ok);
  `pi-preflight --only completions` → `ok no unread failed completion`.
- **Lives in**: `bin/pi-done` (`_event`, `_is_cancelled`, `cmd_check`, `cmd_notify`, selftest), this
  incident.

## INC-154 — a cap-starved row was reported as a dead consumer, so the guard named the wrong cause (2026-12-10, task #802)

- **What happened**: `pi-text check` (the `pi-preflight --only text` gate) failed over
  `grove-audience` 38.9 h late and `job-discovery` 37.1 h late, both with zero dispatch attempts in
  24 h. The message said "the consumer is not working it", but the consumer had run every 10 min;
  the day's 6 slots were already spent by daily rows at 08:58, so a weekly row was invisible to the
  cap by construction. The check named the one cause that was false, and the row stayed late until
  a session read the ledger by hand.
- **Cause**: the guard tested only `late > 2 h and due_tries == 0`, which is equally true of three
  different states: an empty declared queue (idle), a fully spent cap (starved), and a consumer
  that is not running its rows (stranded). It printed one fixed sentence for all three.
- **Fix applied**: the due consumer buys one slot past a spent cap for any row more than 24 h late
  with no attempt (`starved_rows`, route `due-starved` in the ledger, `DUE_STARVED_S`); `cmd_check`
  now measures and names the state: an empty queue is silent (split_idle rolls it forward without
  a session), a spent cap is `cap-starved: N/M slots today` unless a starvation slot has fired for
  that row in the last hour, and only an unspent cap is `the consumer is stranded`.
- **Guard, and it runs**: `tests/pi-text.sh` pins all three readings (idle silent, cap-starved,
  stranded) and the dispatch side (a 39-h row runs past a spent cap, the 3-h row waits, the
  `due-starved` ledger row exists), and the suite ran twice with identical output.
  `pi-preflight --only text` → `ok`; `pi-text check` → `ok`.
- **Lives in**: `bin/pi-text` (`starved_rows`, `cmd_dispatch_due`, `cmd_check`), `tests/pi-text.sh`,
  this incident.

## INC-155 — a foreign pack's key crashed the scorer instead of refusing it (2026-12-10, task #807)

- **What happened**: `bin/pi-audience score --pack ~/Projects/overfit/design/audience/pack7 ...` exited 1
  on a Python traceback — `KeyError: 'written'` inside `load_panel` — instead of saying the pack was not
  this tool's. The pack was real and readable; it had been made by the project's own
  `design/audience.mjs`, which freezes a key of `live`/`dead`/`minutes`/`hold`/`made`, while
  pi-audience freezes `claim`/`build`/`control`/`steps`/`gate`/`written`. Same directory layout
  (`a.txt`, `b.txt`, `key.json`, `panel-*.json`), different instrument.
- **Cause**: two tools share an on-disk shape, and `key_for` returned `json.load` with no schema check,
  so the first `key["written"]` was the error path. A traceback names a line number, not the defect:
  the user cannot tell a corrupt pack from a pack that belongs to another tool, or from a pi-audience bug.
- **Fix applied**: `validate_key` runs inside `key_for`, so every verb (`score`, `rate`, `submit`) gets
  the same refusal, exit 2: the missing field list, any `live`/`dead` pair named as the other tool's key
  with its own command, and the re-pack line. Type checks follow (slots, steps, non-empty claim, numeric
  gate, 64-hex `written` per slot) so a hand-edited or half-written key is refused the same way.
- **Guard, and it runs**: `tests/pi-audience.sh` case 13 builds a `design/audience.mjs`-shaped pack and
  asserts rc 2, the missing-field list, the owning tool named, and zero `Traceback`/`KeyError` lines;
  case 5 re-asserts a native pack still scores. The suite ran green (32 checks, twice, identical output).
- **Lives in**: `bin/pi-audience` (`KEY_REQUIRED`, `validate_key`, `key_for`), `tests/pi-audience.sh`,
  this incident.

## INC-156 — a verdict exit code paged a phone, and a shell typo turned a REJECT into HOLD (2026-12-11, task #815)

- **What happened**: two detached `pi-done` jobs finished with codes their own scripts design:
  `mentor/watch.sh` exits 3 after 2 h when the mentee host never answers, and the self-improve chain
  exits with `confirm.py decide`'s code, where 2 is HOLD and 3 is REJECT. Neither was launched with
  `--expect-rc`, so `pi-done check` filed a p1 task and texted a phone twice for two non-failures.
  Worse, the chain's HOLD was false: `run_dev` read the run directory with `grep ' → ' | tail -1`,
  which matched a per-task progress line. That string reached `gate.py` as `--dev-base`, the missing
  file raised `FileNotFoundError`, the traceback exited 1, and `cmd_decide` treats *any* nonzero floor
  rc as "the floor did not accept" and returns 2 — so a candidate that regresses the pinned suite
  (`stale-cache` 3/3→1/3, `audit-mix` 3/3→0/3) was reported as an inconclusive HOLD. The wrapper was
  a `/tmp/confirm-chain-381.sh`; the tmp reaper had already deleted it, so the failing code could not
  even be read.
- **Cause**: two seams with no contract. (1) An exit code carried two meanings — "the job broke" and
  "the job's verdict is negative" — and `pi-done` can only page on nonzero, so a verdict became an
  alarm. (2) A decision tool took a path from a human-shaped log line, and the same nonzero code path
  served both "file missing" and "floor rejected", so a crash read as evidence.
- **Fix applied**: `confirm.py decide` refuses a `--dev-base`/`--dev-cand` that is not a readable
  result.json (`REFUSE: … is not a file — name a run's result.json`, rc 1) *after* the provenance and
  sealed-answer checks, so integrity still wins; `gate.py` prints `VOID: cannot read a result file`
  instead of a traceback; `run.py` prints a machine line `OUTDIR <path>` so no wrapper greps prose;
  the chain now lives in `selfimprove/confirm-chain.sh` (a tracked path, not /tmp), reads `OUTDIR`,
  checks `result.json`, reuses an already-frozen family instead of re-freezing it, and maps decide
  0/2/3 to exit 0 with `VERDICT=ACCEPT|HOLD|REJECT` — the job succeeds and the verdict is in the log.
- **Guard, and it runs**: `selftest_confirm.py` case 13 hands decide a progress line as `--dev-base`
  and asserts the refusal; `selftest_gate.py` case 37 asserts an unreadable pair is `VOID` at rc 1;
  `selftest_chain.sh` stubs decide at 0/2/3/1 and asserts rc 0 + the verdict word for the first three
  and rc 7 for a broken decide. All three suites green: 13/13, 36/36, 5/5.
- **Still open**: `mentor/watch.sh` keeps its exit 3 (the verdict is real and `pi-wait`-readable), so a
  relaunch must pass `pi-done run --expect-rc 3 …`; filed rather than changed, because the host is off
  the LAN (no ARP entry, no route) and the watch's next launch belongs to whoever reopens that channel.
- **Lives in**: `selfimprove/confirm.py`, `selfimprove/gate.py`, `selfimprove/run.py`,
  `selfimprove/confirm-chain.sh`, `selfimprove/selftest_confirm.py`, `selfimprove/selftest_gate.py`,
  `selfimprove/selftest_chain.sh`, `selfimprove/decisions.md`, this incident.

## INC-157 — a multi-line decorator read as dead code and blocked the weekly publish (2026-12-10, task #816)
- **What happened**: `pi-publish.service` exited 3 at 20:27 EST with `BLOCK: snapshot slop 0 -> 1`,
  which reads as "the snapshot carries slop the live tree does not". It did not: the live tree also
  counted 1 (`pi-preflight slop` failed too, and nobody had run it since the finding appeared). The
  finding was `dead selfimprove/selftest_gate.py _c_unreadable`, a `@case(...)` test registered by
  its decorator; the decorator's arguments wrap onto a second line, and pi-slop only asked whether
  the *single* line above the `def` starts with `@`. INC-156's fix added that case, so a correct
  fix for one incident silently armed a false positive that stopped publishing.
- **Cause**: the decorator test was line-based against a syntax that is not line-based. A guard
  that skips a class of real code by pattern-matching its first line inherits the same fragility as
  the code it is reading.
- **Fix applied**: `bin/pi-slop` gains `decorated()` — it walks back over the bracket-balanced
  argument continuation (up to 12 lines) and asks for the `@` that opened it, so a decorator may be
  one line or five and the def is skipped either way; the live tree's count returns to 0, matching
  `tests/slop-baseline.json`.
- **Guard, and it runs**: `tests/pi-slop.sh` pins both directions in one fixture — a multi-line
  `@case("why", 1,\n      "text")`-decorated `def` must NOT be reported while an undecorated twin
  `plain_fn` in the same file must be, so a tool that simply ignores decorators fails the test.
  13/13 green; `pi-preflight slop` 0/0; `pi-publish` (plan) no longer emits BLOCK.
- **Lives in**: `bin/pi-slop`, `tests/pi-slop.sh`, this incident.

## INC-158 — a pin that found a sibling through the ambient PATH was rc=127 in every detached run (task #820)
- **What happened**: `pi-tool check pi-speckit` failed `test failed: rc=127` in the publish gate on
  and off from 2026-12-03 to 2026-12-11 (8+ runs, the last six in a row), while `bash
  tests/pi-speckit.sh` in a session was green. The output ended after the route lines with no `FAIL`
  line at all, which is why it read as flakiness rather than a defect: rc=127 is `pi-speckit init`
  saying `specify: command not found`, and `set -e` carried it out of the pin.
- **Cause**: `bin/pi-speckit` called `specify` bare. It is found only when `~/.pi/agent/bin` is on
  `PATH`, which an interactive session has and a detached unit does not — so the pin measured the
  *caller's* environment, and the guard passed exactly where nobody needed it.
- **Fix applied**: the CLI is resolved as a sibling first (`$ROOT/bin/specify`), then from `PATH`;
  absent in both, `init` exits 2 with the paths it looked at instead of 127. `PI_SPECKIT_CLI`
  overrides it so the refusal itself is pinnable. `tests/pi-preflight.sh`'s `speckit: the guard exits
  0 on a good tree` was the same 127 in a second pin and is fixed by the same change.
- **Guard, and it runs**: `tests/pi-speckit.sh` re-runs `init` under `PATH=/usr/bin:/bin` (the PATH a
  systemd unit gives) and asserts rc=0, and asserts rc=2 with a bogus `PI_SPECKIT_CLI`. Negative
  control, measured: revert the init line to bare `specify` and the pin exits 127 with no FAIL line
  under that PATH — the exact signature that was misread for 8 days.
- **Lives in**: `bin/pi-speckit`, `tests/pi-speckit.sh`, this incident.
- **Follow-up (task #825, 2026-12-11)**: the same pair of pins failed 4x more on 12-10/11 before
  the fix landed, and the pi-preflight cell only said `green rc=scaffold-failed` because it threw
  init's output away. It now prints the cause (temp path normalised), and the gate
  `bin/pi-tool check pi-preflight pi-speckit` was measured green twice, under `PATH=/usr/bin:/bin`
  (the systemd PATH that produced the 127s) and under 3.6x wall-clock contention.

## INC-159 — a 452 s local-selfimprove run died parsing its own run dir after the measurement succeeded (task #821)
- **What happened**: `pi-done` recorded `FAIL j36350233 local-selfimprove` at 2026-12-11T04:18:08Z with
  a `FileNotFoundError` on `…/runs/20261210T231036-base\nOUTDIR …/runs/20261210T231036-base/result.json`.
  The run itself was fine (6 tasks, 6219 tokens, 451.9 s, `result.json` on disk); the wrapper crashed
  before it read the record, so the day had no report and the agenda got a p1 task.
- **Cause**: `bin/pi-selfimprove-local` took the run dir as `run.stdout.strip().split("→ ")[-1]`, but
  `run.py` prints the path twice — `tokens … → <dir>` and then a bare `OUTDIR <dir>` — so the slice
  returned both lines as one filename.
- **Fix applied**: `run_outdir()` prefers the `OUTDIR ` line, falls back to the tail of a `→ ` line,
  and `main` now refuses with the path it looked at (exit 1, one line) instead of a traceback when
  `result.json` is absent. The lost day was rebuilt from `runs/20261210T231036-base/result.json` into
  `selfimprove/local-20261210T231036Z.md` (0/6, marked as rebuilt; the propose step never ran).
- **Guard, and it runs**: `tests/pi-selfimprove-local.sh` pins `run_outdir` on the exact two-line
  stdout, on a plain `→ ` line and on no-path output — pure, no router. Verified end to end on
  2026-12-11 with a real one-task run (`--tasks hash-blob --no-propose`, 118.6 s, rc=0, JSON line and
  report written); the smoke artifacts were removed afterwards.
- **Lives in**: `bin/pi-selfimprove-local`, `tests/pi-selfimprove-local.sh`, this incident.

## INC-160 — a single sent sentence shut the publish gate for good (task #783)
- **What happened**: `pi-preflight`'s `no decisions asked` failed on one outbox row from
  2026-12-11T06:20:21Z ("Want me to re-arm a 12 h watcher … or leave it?"), and because the check
  scans every row after the 2026-11-30 rule date with no way to record a correction, it would have
  failed every publish from then on. Six other checks went green on their own; the gate stayed shut
  for 3 h and the `publish-watch` row's only signal was a stale-block line 57 h old.
- **Cause**: the guard had no closure path. A text is immutable once sent, so the defect class is
  the *check*, not the text: an unfixable historical row read as a live defect forever.
- **Fix applied**: `no_decision_asks` skips rows at or below the highest timestamp in
  `text/decision-asks-ack.jsonl`, and only there — a newer ask still fails. The ack is written by
  `pi-preflight --ack-decisions TS --note "the correction"`, which refuses an empty note so
  acknowledging is a recorded correction, not a silence.
- **Guard, and it runs**: measured 2026-12-11 01:28 EST — `pi-preflight decisions` exited 1 with the
  row, `--ack-decisions` exited 0, and the same check then exited 0; `pi-preflight publish` exits 0.
- **Lives in**: `bin/pi-preflight` (`no_decision_asks`, `--ack-decisions`), `text/decision-asks-ack.jsonl`.

## INC-161 — a root-owned copy in /tmp failed the hourly tmp-reap row forever (2026-12-11, task #828)

- **What**: the `tmp-reap` row failed every hour from 01:11 with
  `FAIL /tmp/aghstats.db: Operation not permitted | reaped 281 entries 8.8M`. The file was 131072 B,
  `root:root 0600`, in a root-owned sticky `/tmp`. `journalctl` named the producer:
  `sudo /usr/bin/cp /var/lib/adguardhome/data/stats.db /tmp/aghstats.db` at 01:11 — my own debug copy
  of AdGuard Home's stats DB, one of two (`/root/aghstats.db` was the other).
- **Cause**: not the residue — the reaper's model. `pi-tmp` tried a plain `os.unlink`, and in a sticky
  directory the unlink right belongs to the file's owner, so uid 1000 can *never* remove a uid 0 file:
  EPERM every hour, counted as `failed`, exit 1, row red, file still there 2 h later. A row that
  cannot succeed by construction is not a defect report, it is noise that hides the real ones.
- **Fix applied**: `pi-tmp reap` retries a foreign-uid entry with `sudo -n rm -rf --one-file-system
  -- PATH` (passwordless here) and, when that is refused or `--no-sudo` is given, prints
  `SKIP not ours PATH (uid N); needs \`sudo rm -rf -- PATH\`` and keeps the row green. The
  `reaped N entries X` line now counts bytes actually removed, not bytes seen.
- **Guard, and it runs**: `tests/pi-tmp.sh` builds a root-owned sticky root as uid 1000 (uid 0 file,
  1777 dir), proves the escalation removes it and that `--no-sudo` names it with rc 0; run twice,
  green both times, 2026-12-11 03:2x EST. `bin/pi-tool check pi-tmp` and `lint` both pass.
- **Measured after**: the same row now exits 0 — `reaped 142 entries 22.3M from /tmp`, and
  `/tmp/aghstats.db` is gone (the live DB is `/var/lib/adguardhome/data/stats.db`, untouched).

## INC-162 — burn2x billed the machine for its own alarm, eight times over (2026-12-11, task #837)

- **What**: `control-wake` filed p1 #837 at 18:20Z on `burn2x: last hour $0.103 vs baseline $0.017/h
  (limit $0.03)`. The two hours behind it were $0.175 (15Z, 252 tool calls) and $0.103 (16Z, 109) —
  task sessions building GROVE by text (#832/#833/#834), i.e. exactly the work the owner asked for.
  #837 was the third control-wake task in the journal (#470, #544, #837) and the eighth arm.
- **Cause**: two instruments, both wrong. (1) The baseline is the *median* of active hours, so it
  measures the idle machine ($0.017/h now, $0.036 on 11-27) and drifts down as the machine idles —
  2x it is $0.03, and one task session clears it. (2) The floor `0.10` was called a "material
  dollar", but 111 of 509 active hours in the 27-day cache spent >= $0.10: ordinary, not anomalous.
- **Measured, by replaying 27 days of the transcript cache (509 active hours, owner chat excluded)
  through the rule itself**: median / 1 prior hour / floor $0.10 (the old rule) = 11 arms, 8 of them
  $0.10–0.16 work hours, one every 3.4 days. median / 2 prior / floor $0.10 = 5 arms (two more
  $0.11–0.15 three-hour runs of ordinary work). median / 2 prior / floor **$0.20** = 2 arms, both in
  the 11-15/11-16 era ($2.0 and $1.4 in an hour against a $0.45 median) — the shape a runaway has:
  several unattended sessions an hour, for hours.
- **Guard, and it runs**: `burn2x` requires `sustained_h: 3` consecutive completed hours over the
  limit and a `floor: 0.20`, and its detail now says which of the two held it. `pi-control selftest`
  pins all of it — "burn2x holds #837's ordinary work hours" (today's real 0.0231/0.1746/0.1031
  series must clear with the floor named), "burn2x holds a two-hour spike" (consecutive-hours rule),
  and "burn2x fires on a sustained 2x" still arms on three $0.50 hours: 49/49 cases,
  `tests/pi-control.sh` green, `pi-control wake` exit 0 on the live cache.
- **Cost, stated**: a real runaway now arms one hour later, and a sustained $0.15/h loop is left to
  the caps (`text-work` $4/24h, backstop $12) instead of to a p1 session that costs more than the
  excess it reports.

## INC-163 — the weekly update killed its own launch at the admission wait it asked for (2026-12-11, task #838)

- **What**: the `updates` row (20:20Z) ran `pi-update apply --detach --quiet --admit-wait 120` and
  filed p1 #838 with a raw `subprocess.TimeoutExpired` traceback. The launcher passed `--admit-wait 120`
  to `pi-done run` inside `subprocess.run(..., timeout=120)`, so a job legitimately queued for a heavy
  slot (mentee relay watch + a session held both) was killed at the exact second its wait expired —
  and `cmd_apply` never caught `TimeoutExpired`, so the row reported a crash, not a queued update.
  The launch did not happen: 49 system packages and pi 1.9.1 had been pending since 2026-12-04.
- **Cause**: a timeout equal to the wait it delegates to; no `except` on the one call that can raise;
  and a refusal that exits 1 is booked as a failed task instead of a row that stays due.
- **Guard, and it runs**: `launch_timeout(wait) = wait + 90` (floor 90) so the launcher always outlives
  the queue it asked for, and both the timeout and an admission refusal now exit 3 with pi-agenda's
  `DEFERRED_MARK` ("pi-admit: refused") — the tick books `deferred`, keeps the row due for the next
  tick and files no task. Pinned in `tests/pi-update.sh` (arithmetic invariant, refusal → exit 3 +
  marker, plain failure → exit 1 with no traceback), run twice by `pi-tool check pi-update`.
- **Lives in**: `bin/pi-update` (`launch_timeout`, `DEFERRED`, `cmd_apply`), `tests/pi-update.sh`.

## INC-164 — one transient error filed 18 p1 bugs, and the near-window warning was invisible (2026-12-11, tasks #840–#860)

- **What**: the mentor watchdog saw the mentee's last turn end in a 400 (context over its 16,384
  window) and filed **18 identical p1 bugs in 9 minutes** — #840, #843–#860 — each a session the
  task loop may open, which is what woke this one. The owner's complaint (15:50) had been about the
  17 texts; the bugs were the same flood after the texts were capped.
- **Cause**: `key_of` in `mentor/watchdog` stripped the age *after* the tr, so `error:150s` and
  `error:211s` keyed differently — no dedup stamp was ever hit and the bug title moved with the age.
  Second, `health` prints warnings on the line after the state, and the watchdog alerted only
  `head -1`, so `overflow:15506 of 16384 at last compaction` (the actual reason for the 400) was
  read and discarded on every tick.
- **Guard, and it runs**: three layers. `bin/pi-agenda bug` refuses a defect already open with the
  same title and ref ("bug #N already open for this defect — not filed again"), so no caller can
  pile rows for one defect; `key_of` keeps only the token before the first colon (`error`,
  `watcher-down`, `overflow`); and the watchdog evaluates every line health prints, not just the
  first. `tests/pi-agenda.sh` (repeat defect = 1 row, same title under another ref = 2) and
  `tests/mentor-watchdog.sh` (age-varying verdict = 1 alert / 1 stamp, line-2 warning alerted and
  deduped, healthy verdict retires a stale instruction) pin all three; both run twice and diff under
  `pi-tool check`.
- **Lives in**: `bin/pi-agenda` (`cmd_bug`), `mentor/watchdog` (`key_of`, per-line verdicts),
  `tests/pi-agenda.sh`, `tests/mentor-watchdog.sh`.

## INC-165 — the watchdog's ruler was 15% low, and no check could see a budget that cannot fit (2026-12-11, task #862)

- **What**: the `overflow` alert read `15506 of 16384` while the model server had just refused the
  same context as **18331** prompt tokens. Two defects sat behind the number: the token count is
  Pi's chars/4 *estimate*, 15% under the server's own count on this conversation; and the compaction
  budget was never checked against the window at all, so Pi's defaults (reserve 16384, keep 20000)
  on a 16384 window — where the trigger `window - reserve` is <= 0 — read as healthy.
- **Cause**: the watchdog trusted one number with no instrument beside it, and `mentor/health.py`
  reported `window=16384` as a literal while nothing read the mentee's `settings.json`/`models.json`.
- **Guard, and it runs**: `mentor/health.py` reads both config files and prints `budget=ok` or
  `budget=bad:<why>` — bad when `reserveTokens >= window` (compaction can never trigger) or
  `keepRecentTokens >= window - reserve` (the kept tail alone re-crosses the trigger) — and prints
  the server's own `prompt_tokens` from the last refusal next to the estimate, plus the measured
  `estimate_gap`. `mentor/health` turns `budget=bad` into a `budget-bad:` verdict and scales the
  overflow threshold by the measured gap (`window * (100-gap)%`), so the alert says
  `est 15% under, real ~18242` instead of claiming the context fit. The mentee's budget is now
  reserve 8192 / keep 4096 (was 4096/4096, threshold 7168 real tokens lower), and the kit template
  that writes a fresh config carries the same numbers. `tests/mentor-watchdog.sh` pins that
  `budget-bad` alerts once and not once per tick (negative control: dedup window 0 -> 5 alerts).

- **Second defect, found and fixed 2026-12-11 (task #870, this is the `overflow-2` bug)**: the
  overflow verdict judged `tokensBefore` — the size Pi compacted AWAY, always the largest the
  context got — so a compaction that worked perfectly read as "real ~18242 of a 16384 window" and
  texted a p1 task. Measured in the same journal: compaction 2 at 15506, then served turns of
  **3518** and **4674** real prompt tokens that ran for eight hours. The verdict is now the LIVE
  context the server was sent (`live_tokens`, the first post-compaction `usage.totalTokens`), and
  the roof is `window - maxTokens`, the point where no answer can be generated.
- **Second guard, and it runs**: `mentor/health.py` runs on the mentee's host from `/tmp`, pushed by
  hand once — the 15:26 copy there had no `live_tokens`, which would have read as 0 and been
  permanently green. `health.py` now prints `healthpy=2`, `mentor/health` exits 4 with
  `stale-ruler:` when the remote copy cannot name its version, and `mentor/health --deploy` ships
  it. `tests/mentor-health.sh` pins the live count, the reset on compaction, and the three verdict
  cases (silent at 4674, overflow at 18242, overflow at 13000 with 4096 tokens to generate).
- **Lives in**: `mentor/health.py`, `mentor/health`, `mentor/watchdog`, `tests/mentor-watchdog.sh`,
  `tests/mentor-health.sh`, and the mentee's `settings.json` + `/mnt/ventoy/pi-kit/pi-runtime.sh` on their box.

## INC-166 — a clean reboot that never landed was filed as a kernel crash (2026-12-12, task #872)

- **What**: `shutdown -r +3` at Fri 2026-12-11 20:20:47 reached `Reached target System Reboot`
  at 20:24:15 (8 shutdown markers, no lockup, no host OOM, taint 0, `mode=cold type=acpi`), and
  the box then sat **powered off for 1466 s** until a hand on the button. The detection was right
  — `pi-boot` named it `REBOOT DID NOT LAND`. The *story* was wrong: the bug it filed (#872) said
  "its last 40 lines carry no shutdown marker" and the PDSA cycle it opened (60) hypothesised "a
  wedged kernel ... nothing could restart the machine". Both texts were hardcoded to the crash
  case, so the next session's only starting point denied the evidence the same tool had written
  in `forensics/last-crash.md`.
- **Cause**: `escalate()` built one repro string and one plan string for every kind of end, and
  the kind (`failed_reboot` / `no_shutdown` / `unknown`) was computed and then never read.
- **Guard, and it runs**: the text is a pure function, `escalation_text(f, md)`, which branches
  on the measured kind — a failed reboot files "the shutdown was CLEAN: N marker(s) including
  Reached target System Reboot, then Ns with no boot at all" and a plan that says it was *not* a
  crash, names `mode/type`, and targets dark seconds after a reboot target < 420; the crash story
  survives verbatim for a stop that really had no shutdown marker. `pi-boot`'s selftest pins all
  three cases with the same fixture flipped between kinds (so the pin cannot pass on a template),
  `tests/pi-boot.sh` holds the case count, and `/sys/kernel/reboot/{mode,type}` now lands in the
  forensics record beside the watchdog, because a failed reboot is a claim about that pair.
- **Still open**: whether this firmware can power itself *on* from S5 on an RTC alarm
  (`/proc/acpi/wakeup` names no RTC line) — the only guard that would have closed the 24 min
  without a human. Filed as its own task, since proving it requires powering the box off.
- **Lives in**: `bin/pi-boot` (`escalation_text`, `watchdog_state`, selftest), `tests/pi-boot.sh`.

## INC-167 — the mentor's ruling was erased 60 s before it could be delivered (2026-12-11, task #873)

- **What**: the mentee's compaction budget became unfittable (`reserveTokens` 22000 against the
  16384 window its `models.json` declares; its server is actually started `-c 24576`, so 22000 fits
  neither roof). The watchdog texted and filed a p1 at 22:23 and wrote `state/next-instruction`, the
  queue `mentor/converse` delivers on its next finished turn. The mentee was busy, so the very next
  tick read `busy:` on line 1 and cleared the queue: the instruction existed for under a minute and
  was never delivered. The *alert* was right; the *coaching* silently never happened.
- **Cause**: the healthy-state branch of the watchdog keyed on the first line only (`idle:*|busy:*`
  ⇒ `rm next-instruction`), while warnings arrive on line 2. Any standing condition is therefore
  invisible whenever the mentee is generating — which is most of the time.
- **Guard, and it runs**: the clearing branch now requires the *whole* verdict to be clean
  (`[ -z "$warns" ]`), so an instruction outlives a busy line with a warning under it;
  `tests/mentor-watchdog.sh` pins both halves (plain `idle:` still retires it, `busy:` + a warning
  keeps it), verified live on 2026-12-11 23:30 — instruction present after a restart with the
  mentee still busy.
- **Same turn**: the ruler that fired the verdict judged the budget only against the *declared*
  window, which is not the roof a request is refused at when the server is started with another
  `-c`. `mentor/health.py` now prints `window_served`/`budget_served` from the live `llama-server`
  args and `mentor/health` emits `window-skew:` naming both numbers; a skew shares the budget-bad
  alert key, so one fact is one text and one bug (#873/#875 arrived 59 min apart).
- **Lives in**: `mentor/watchdog`, `mentor/health`, `mentor/health.py`,
  `tests/mentor-watchdog.sh`, `tests/mentor-health.sh`.

## INC-168 — a release tree landed mode 0700 again, and no session could see it (2026-12-12, task #868)

- **What**: after the 2026-12-11 update, `current-version` said 1.10.0 while the owner's `pi`
  printed `1.9.1` and a fallback line: `/root/.pi/agent/install/releases/1.10.0` was `drwx------`
  root:root, so the managed binary was unreachable. Every session started after 20:55 EST ran on
  1.9.1 while the pointer named 1.10.0 — a silent downgrade, not a crash.
- **Cause**: a `sudo pi update self` outside `pi-update apply` rebuilt the tree as root; the
  INC-30 chmod lives inside `apply`'s pi-self step only, so this path skipped it.
- **Guard, and it runs**: `bin/pi-update launcher` is the daily `launcher-check` agenda row
  (priority 1, `file_failure` on rc≠0) and `pi-preflight updates` calls `pi_launcher_ok()`; both
  demand a bare version matching `current-version`. It fired here on first run. The window was
  bounded by that row's cadence (next due 2026-12-12 17:11Z), not by silence.
- **Fix measured**: `chmod -R a+rX releases/1.10.0` → `pi --version` 1.10.0, `pi-update launcher`
  rc 0, `pi-preflight updates` ok, `pi-update status` attention 0.
- **Lives in**: `bin/pi-update` (`pi_launcher_ok`, `apply` pi-self chmod), `bin/pi-preflight`
  (`updates`), agenda row `launcher-check`, `tests/pi-update.sh`.

## INC-169 — the watchdog called a post-compaction session starved for 42 minutes (2026-12-12, task #879)

- **What**: four turns ended `stopReason=length` with 1 output token, then Pi's recovery exhausted and
  the journal stopped; the mentee compacted at 02:09Z (`compactions=5`, 16,801 tokens compacted away)
  and its next request was a 4,386-token prompt at 3.5 tok/s prefill. `mentor/health` still printed
  `starved:5 …` because `state` is computed from the last *message*, and a compaction/context_edit
  after it is not a message. A watchdog that calls a working session starved sends the mentor to fix
  the wrong thing.
- **Cause**: the verdict had no staleness rule: the starved run measured a context that had been
  reset since, and no turn had been measured in the new one.
- **Guard, and it runs**: `health.py` tracks `last_assistant_ts` vs `boundary_ts` (newest compaction
  or context_edit) and sets `starved_stale=1`; `state=starved` only when the run is not stale, and
  `mentor/health`'s busy line names the superseded run. `tests/mentor-health.sh` pins a fixture whose
  compaction follows the one-token turns and demands `state!=starved`, `starved_stale=1`, and a
  `busy:` line that still says "superseded a 5-turn starved run". Measured after deploy: line 1
  `busy:768s generating after a compaction superseded a 5-turn starved run (model 362% cpu)`, and
  `budget-bad:keep-4096-over-headroom-2576` still spoken — the underlying budget is not hidden.
- **Lives in**: `mentor/health.py`, `mentor/health`, `tests/mentor-health.sh`.

## INC-170 — the budget ruler called a reserve below the output cap "ok" while the mentee starved (2026-12-12, task #880)

- **What**: four turns in a row ended `stopReason=length` with 1 output token at prompts of
  20,748–20,895; the mentee's `settings.json` had `reserveTokens=4096`, its model `maxTokens=8192`
  on a 24,576 window. Pi compacts at `window - reserve` = 20,480, but at that trigger only 4,096
  tokens remain and an answer may need 8,192, so every request was cut to one token and no tool
  call could fit. `health.py`'s `budget_of()` printed `budget=ok` throughout, because it checked
  only `reserve < window` and `keep < window - reserve`.
- **Cause**: the compaction trigger was checked from one side (can compaction bring the context
  under the trigger) and not the other (does the trigger leave room for the model's output cap).
  A reserve smaller than `maxTokens` is a trigger that fires after a full answer no longer fits.
- **Guard, and it runs**: `budget_of()` now takes `max_tokens` and returns
  `bad:reserve-<res>-below-max-tokens-<n>`; `healthpy=4`. `tests/mentor-health.sh` pins reserve
  4096/max 8192 as bad, 18000/8192 as ok, 8192/8192 as the fitting boundary, 8191/8192 as bad.
  Deployed with `mentor/health --deploy`; live verdict `budget=ok` at reserve 18000.
- **Fix measured**: the mentee compacted (`tokensBefore=16801`, `compactions=5`) and is generating
  tool-call turns again — `live_tokens=7493`, `out_last=74`, `starved_run=0`, journal advancing.
- **Lives in**: `mentor/health.py`, `mentor/health`, `tests/mentor-health.sh`.

## INC-171 — a reboot reaped the mentee's supervisors, and the row could only page (2026-12-12, task #886)

- **What**: the 12:28Z boot left `mentor/converse`, `mentor/watchdog` and the inotify stream gone; the
  agenda row `mentee-supervisor` ran `mentor/liveness`, which reported `converse not running` five
  times and filed task #886 while the mentee stayed unwatched. The same loop had been stopped by hand
  with SIGTERM at 02:00Z and 04:22Z (see `events/done.jsonl`), so a reboot was not the only way to
  lose it.
- **Cause**: the supervisors were transient `pi-done` units. A transient unit is not enabled at
  `default.target` and does not survive a reboot, and the agenda row was a *check*, so its only
  possible response to an absent process was a page.
- **Guard, and it runs**: the three supervisors are systemd user units
  (`~/.config/systemd/user/mentor-{converse,watchdog,safety-net}.service`, `Restart=always`,
  `RestartSec=10`, `StartLimitIntervalSec=0`, `WantedBy=default.target`, `Linger=yes`), and the row
  now runs `mentor/supervise`, which enables and starts a unit that is not `active`, waits on the
  `stream up` log line via `pi-wait` (no timer), then asks `mentor/liveness`. Measured: killing the
  converse process brought a new one back inside 10 s with `liveness` exit 0.
- **Lives in**: `mentor/supervise`, the three user units, agenda row `mentee-supervisor`, `mentor/liveness`.

## INC-172 — the mentee's window fix was live-only, and an alert could replace a queued question (2026-12-12, task #864)

- **What**: the mentee raised its live window to 24576 (`models.json` and `llama-server -c`), which
  retires the exact msg-51 refusal (18,331 real prompt tokens vs a 16,384 roof). But
  `/mnt/ventoy/pi-kit/pi-runtime.sh` still wrote `"contextWindow":16384` and started the server with
  `-c 16384`, and that launcher rewrites `models.json` on every launch — the next boot re-creates the
  refusal. Separately, `mentor/watchdog alert()` wrote `state/next-instruction` unconditionally, so an
  alert arriving while a hand-written mentor question sat there replaced it (the sha only protected
  it from retirement, not from the next alert).
- **Cause**: `mentor/health` judged the declared window and the running server (`window-skew`) but not
  the launcher that will replace both; and the mentor queue was a single slot.
- **Guard, and it runs**: `health.py` prints `window_launch`/`launch_declared` read from the launcher
  (never run); `mentor/health` emits `window-revert:launcher-serves-<n>-live-<m>` or
  `launch-skew:…`, `healthpy=5`, pinned in `tests/mentor-health.sh`; `mentor/launch-ok` exits 0 only
  when the launcher serves at least the live window (unreachable = exit 2). The queue is now a fifo:
  `next-instruction.next` is promoted by `mentor/converse`, a hand question is not displaced by
  `alert()`, and retirement checks both slots; `tests/mentor-queue.sh` pins delivery order and stamp
  promotion.
- **Lives in**: `mentor/health.py`, `mentor/health`, `mentor/converse`, `mentor/watchdog`,
  `mentor/launch-ok`, `tests/mentor-health.sh`, `tests/mentor-queue.sh`.

## INC-173 — "starved" named the output budget while the reserve set the answer room to negative (2026-12-13, task #897)

- **What**: the mentee's four one-token turns (23:29–23:31Z, `stopReason=length`, output 1, total
  12461→12559) were reported as `starved … the output budget, not the journal`, and `budget=ok` was
  printed on the same screen. Measured on the box: `window=24576`, `reserve=18000`,
  `keepRecentTokens=4096`, `maxTokens=8192`; `/slots` showed the last request carried
  `max_tokens:1 n_predict:1` at `n_prompt_tokens=12558`.
- **Cause**: Pi compacts at `window - reserve` and reserves `reserve` for the answer, so the trigger
  here is 24576−18000 = **6576** — smaller than the context a compaction leaves behind (its own
  summary 11325 chars ≈ 2.8k tokens, `keepRecentTokens` 4096, system prompt and tools). The first
  post-compaction prompt was 12558, i.e. 5983 over the trigger, so the answer room was negative and
  the request was clamped to one token — a turn that cannot carry a tool call. The ruler compared
  reserve with the window and with `maxTokens`, never with the context the compaction actually left,
  and the compaction summaries grow on every pass (7229→11325 chars over seven), so each repair
  compaction moved the prompt further over the trigger.
- **Guard, and it runs**: `health.py` prints `trigger=window-reserve` and returns
  `budget=bad:live-<n>-over-trigger-<t>` (and the same for the served roof) whenever the measured
  post-compaction prompt is at or above the trigger; `mentor/health`'s starved line now carries
  `the trigger (window W - reserve R) is T, so the prompt is N over it and the answer room is
  negative`, `healthpy=7`, pinned in `tests/mentor-health.sh`. The watchdog does not type into a
  starved session (`starved:*` alerts with an empty instruction, 24 h cooldown), which is what keeps
  this from adding context to a context it cannot answer from.
- **Lives in**: `mentor/health.py`, `mentor/health`, `tests/mentor-health.sh`.

## INC-174 — a false "unreachable" stayed queued for 77 minutes because retirement waited for every warning to clear (2026-12-13, task #906)

- **What happened**: at 13:03:25 this host's Wi-Fi roamed (`CTRL-EVENT-DISCONNECTED reason=4
  locally_generated=1`) and one `mentor/health` tick saw no ssh answer, so the watchdog queued the
  standard alert question — "The mentee is in trouble right now: unreachable". The roam lasted 4 s;
  ssh answered again at 13:03:29. At 13:33 and again at 14:22 the queue still held it, and the alert
  text read `instruction-stale:4640s`, so every message the owner got about the mentee said
  "unreachable" while the box was up, reachable in 0.24 s and compacting a turn.
- **Cause**: two halves of one hole. The watchdog retired a queued alert only on a *fully* healthy
  verdict (`idle:*|busy:*` with an empty warning block), and the mentee always carries warnings
  (`clock-skew`, `budget-bad`, `window-revert`), so retirement never ran for a condition that had
  cleared in 4 s. And converse delivered whatever text sat in `next-instruction`, so the fact was
  frozen at queue time — nothing re-read the world between writing the question and asking it.
- **Guard, and it runs**: `alert()` now writes `<slot>.key` beside `<slot>.watchdog-sha` (the
  verdict key it is asking about); `retire_one` retires that slot the moment the key is absent from
  the live verdict, independently of the other warnings, and `converse` re-validates the key against
  a fresh `mentor/health` read at delivery, dropping an expired alert with an
  `instruction-expired <key>` line in `converse.log` instead of asking a dead question. A
  hand-written question has no key and is never retired (`WATCHDOG_HEALTH` / `MENTOR_HEALTH` are the
  test seams; `WATCHDOG_ONCE` runs one tick). Pinned in `tests/mentor-queue.sh` (5 new checks: per-key
  retirement, a live key kept, a hand question untouched, delivery revalidation, fifo advance), and
  the same file's four-deep promotion checks still pass.
- **Lives in**: `mentor/watchdog`, `mentor/converse`, `tests/mentor-queue.sh`.

## INC-175 — a still-true condition whose alert was silenced lost its only queued question (2026-12-13, task #864/#891)

- **What happened**: `mentor/health` printed `window-revert:launcher-serves-16384-live-24576` on
  every tick (the mentee's `/mnt/ventoy/pi-kit/pi-runtime.sh` still writes `contextWindow:16384` at
  line 79 and `-c 16384` at line 86, checked over ssh at 18:20 EST), and the watchdog's
  `window-revert:*` branch was deliberately `: ` — task #864 owns the fact and `launch-ok` is its
  gate, so no text and no slot. The durability question had been queued by hand on 2026-12-12, was
  delivered once, and the queue then held an unrelated reply notice: launch-ok exited 1 and nothing
  was asking the mentee to change its launcher. The class is "silenced verdict + one-shot question":
  the fact stays true for a day while the queue is empty, which is exactly how #864 lost the day
  before (the fifo was overwritten).
- **Cause**: silencing removed the alert path that *also* writes a queue slot, and no other code
  re-derived the standing question from the live verdict. A hand-queued question is consumed by
  `converse` (`mv next-instruction -> .used`) and nothing put it back.
- **Guard, and it runs**: `mentor/watchdog` has `rearm_standing VERDICT KEY QUESTION`: while the
  verdict still carries the key it writes the question into the first free slot (never displacing a
  hand-written one), keyed `window-revert` and stamped with its sha, so `retire_one` deletes it the
  moment `health` stops printing `window-revert` (a launcher that serves the live window); it is
  re-armed after every delivery. Verified live at 18:21:39 EST: `alerts.log` shows
  `rearm window-revert -> mentor/state/next-instruction`, and a dry-run dispatch carries the
  question into the mentee's prompt. Pinned in `tests/mentor-queue.sh` (6 new checks: queued,
  names the fact, stamped, re-armed after consumption, hand question untouched, retired when the
  fact clears); `tests/mentor-health.sh` and `tests/mentor-launch-ok.sh` still pass.
- **Lives in**: `mentor/watchdog`, `tests/mentor-queue.sh`.

## INC-176 — a p1 task was titled with a cancel while the unread FAIL hid on line three (2026-12-13, task #912)

- **What happened**: the `job-done` row (`pi-done check --quiet`, every 900 s) went red and filed
  task #912 titled "job-done failed: CANCELLED 2026-12-11T20:27:24Z j88197373 mentee watchdog (v2)
  — stopped by the manager (SIGTERM) …". The cancel was not the failure: it does not block `check`
  and never did (`_is_cancelled`, 2026-12-10). The blocker was an `UNSEEN FAIL` printed *after* the
  cancel lines, and `pi-agenda`'s `run_exec` keeps only `head | tail` of a tool's output, so the head
  — a line that explicitly says "no verdict is claimed" — became the task's title and the real cause
  was truncated out. Two sessions can be opened on the wrong defect this way, and the text the owner
  reads names the wrong thing.
- **Cause**: a diagnostic printed its informational rows before its blocking rows, and the consumer
  of that output summarises by first line. Print order was treated as cosmetic.
- **Guard, and it runs**: `cmd_check` prints `UNSEEN`, then `SUPERSEDED`, then `CANCELLED`, so the
  head of the output is always the reason the exit code is 1. Pinned in `bin/pi-done --selftest`:
  "check: the blocking row prints first, a cancel never heads the output" (a ledger with one cancel
  and one FAIL must produce `UNSEEN` as line 1 and still report the cancel). Verified: full
  `--selftest` green (all cases), `bin/pi-tool check pi-done` ok, `bin/pi-tool lint bin/pi-done`
  0 errors.
- **Lives in**: `bin/pi-done` (`cmd_check`, `--selftest`).

## INC-177 — a guard suite that outgrew its row's ceiling died with no record at all (2026-12-14, task #919)

- **What happened**: the `guards-run` row (`exec:~/.pi/agent/bin/pi-tool guards --quiet`, 1d) filed a
  priority-1 task reading only "guards-run failed: timeout after 300s". The suite had grown from 6
  unowned guards (8.4 s, measured 2026-12-14T05:30Z) to 23 when new `mentor-*`, `mem-*` and
  `pi-falsify-*` tests landed, and `agent-ctf` (~151 s) plus `errclass` (~191 s) are most of it. The
  runner had a per-test ceiling but no total budget, and it wrote `events/guards-run.json` only after
  the last test — so `run_exec` killed it by SIGKILL at the row's deadline and nothing on disk said
  which guard was slow, or that 23 were even there.
- **Cause**: two properties were conflated. A per-test ceiling bounds one test; only a total budget
  tied to the caller's ceiling bounds the suite. And a guard runner killed by SIGKILL cannot report
  at all, so its evidence has to be written *per test*, not at the end.
- **Guard, and it runs**: `cmd_guards` takes `--budget` (default: the caller's `PI_AGENDA_ROW_TIMEOUT`
  minus 20 s, the variable `run_exec` already exports for exactly this, task #394), runs stalest-first
  from the recorded `seen` map, does not start a test its remaining budget cannot plausibly hold,
  flushes the state file after **every** test, and treats a test stopped by the budget as *deferred*
  (rc 0, owed the next run, its cut time recorded as a lower bound that raises its next slot) while a
  test that exceeds its own full ceiling is a FAIL naming the ceiling. A guard not recorded green
  within `--max-age` (3 d) is a FAIL, so deferral cannot become permanent silence. Pinned in
  `bin/pi-tool --selftest` (four cases: budget defers, next run starts with the deferred test, a cut
  is not a failure, a cut raises the next slot) and in `tests/pi-tool.sh` (the row's env budget is
  honoured and the tail is deferred, not failed).
- **Lives in**: `bin/pi-tool` (`cmd_guards`, `guards_budget`, `GUARD_MARGIN`, `GUARD_MAX_AGE`),
  `tests/pi-tool.sh`.

## INC-178 — a bug filed about an orphan tool repaired the orphan check (2026-12-14, task #921)

- **What**: `bin/pi-map --check` reported `pi-rule-coverage` as documented only because task #913's
  own title named it; `reference_corpus()` read all of `agenda/schedule.json`, tasks included, so
  filing a task about an orphan satisfied the pattern that was meant to prove something durable
  referenced the tool. With only the rows in the corpus, the orphan set was `pi-rtc`,
  `pi-spend-audit` (both unleased by any doc, skill, row or unit).
- **Cause**: the corpus mixed two kinds of text. A row is the durable caller — it runs the tool on a
  clock. A task is a to-do that vanishes when it closes, so its title is evidence of a *future*
  reference, and counting it made the guard satisfiable by the act of complaining.
- **Guard, and it runs**: `reference_corpus()` loads `schedule.json` as JSON and dumps only
  `["obligations"]`; the selftest case `a task title does not document a tool` plants a tool named
  only in `schedule.json["tasks"]` and requires it to come back an orphan (falsified: with the old
  one-line read restored, that case FAILS). The two orphans were adopted in the same commit —
  `pi-rtc` documented in `skills/reboot`, `pi-spend-audit` in `skills/earning` — so the guard did
  not go red for every later session.
- **Lives in**: `bin/pi-map` (`reference_corpus`, `--selftest`), `skills/reboot/SKILL.md`,
  `skills/earning/SKILL.md`.

## INC-179 — the durability ruler went blind on the launcher fix and called it durable (2026-12-14, task #864)

What happened: after the one-time launcher assist, `/mnt/ventoy/pi-kit/pi-runtime.sh` held the window
in `ctx=24576` and wrote `"contextWindow":$ctx` / `-c "$ctx"`. `mentor/health.py`'s launcher reader
accepted only literal digits, so it reported `window_launch=?` / `launch_declared=?`; the
`window-revert` branch was skipped and `mentor/launch-ok` exited 0 ("durable") without a number.
Cause: unknown was treated as "no revert", i.e. green by omission — the same class as INC/#870.
Guard: the reader resolves `NAME=<digits>` assignments and `$NAME`/`${NAME}` uses; the bash ruler
emits `launch-unknown:` when the launcher still answers `?`; `launch-ok` treats that verdict as exit
2, never durable; both are pinned in `tests/mentor-health.sh` (variable and `$unknown` launchers) and
`tests/mentor-launch-ok.sh` (a blind ruler is exit 2). Verified live 2026-12-14 12:36 UTC:
`window_launch=24576 launch_declared=24576 window_served=24576`, `mentor/launch-ok` exit 0.

## INC-180 — a 94 s network drop became a p1 task that outlived its own fact (2026-12-14, task #941)

What happened: at 16:16:53 UTC the mentee box dropped off the link; `ssh` failed with rc=255
"connect to host 192.168.1.173 port 22: Connection timed out". `mentor/health` retried once, ~0.3 s
after the first attempt, so both attempts sat inside the drop. The watchdog filed p1 #941 at
16:17:26; at 16:18:27, 94 s after the drop began, the verdict retired ("retire unreachable (the fact
it names is no longer in the verdict)") while the row stayed open with `ref: mentor/watchdog` and no
gate, so the task loop opened a whole session (this one) to look at a box that answered in 0.25 s.
Cause: the retry spanned the *attempt*, not the outage class — the outages this link has produced are
4 s (INC-174) and 94 s, and a back-to-back second try can cross neither; and the row it filed had no
fact-check of its own, so nothing could say "the reason for this row is gone" without a session.
Guard: (1) `mentor/health` keeps retrying until `UNREACHABLE_CONFIRM` (120 s, `UNREACHABLE_RETRY`
20 s between tries) has passed since the first failure, so a drop shorter than two minutes is neither
spoken nor filed; the clock midpoint `t0` is re-taken per successful attempt so the added sleeps
cannot read as a two-minute clock skew. (2) The unreachable bug is filed with
`--gate <mentor/health>` (and therefore no `--ref`, since `ref = args.ref or gate:args.gate`), so
`pi-agenda lint` reports the row instead of a session paying for it; no other verdict key gets a gate,
because health exits 0 for a stalled/starved/oversize verdict too and a gate that is always green is
worse than none. Pinned: `tests/mentor-health.sh` (2 failures then an answer within CONFIRM is not
unreachable, 3 attempts; a host absent past CONFIRM is exit 3, keeps trying, names ssh's error) and
`tests/mentor-watchdog.sh` (exports `UNREACHABLE_CONFIRM=0` to pin dedup, not delay). Verified
2026-12-14 17:2x UTC: reachable verdict in 0.64 s, `UNREACHABLE_CONFIRM=25` against 192.0.2.9 spoke
exit 3 after 36 s, a gated test row was named by `pi-agenda lint` and then removed.

## INC-181 — a killed audit's scan erased the evidence pack the next audit needed (2026-12-14)
What happened: the audit row (7 d) scanned a 4.87 d window at 19:14 UTC on 2026-12-14 and the
session was killed at its wall clock before `window.py close`. The next session's `scan` printed
"window 67m" — 4 sessions, 4 asks, one suspect — and the real pack (208 sessions, 261 asks, 345 tool
errors, `friction:bash` and `repo:dirty`) was gone from view.
Cause: `last_window()` returned the `window_end` of the last **scan**, so every re-scan moved the
cursor forward. A killed run therefore spent the evidence, and the docstring ("start = end of the
last recorded one") described the intent the code did not implement.
Guard: `last_window()` now reads the last **close** only (a future close is ignored, not obeyed), so
a scan is idempotent and only finishing an audit moves the window. Pinned by two selftest cases,
`window-start-is-last-close-not-last-scan` and `window-ignores-a-future-close`, in
`skills/audit/scripts/window.py selftest` (32 cases), which `pi-preflight`'s `audit pack` check runs
on every publish. Mutation-checked the same turn: restoring the old scan-based cursor turns both red
(400.0 and 100.0 against 200), restoring the fix turns them green.

## INC-182 — pi-preflight hung with no output because checks had no ceilings (task #955, 2026-12-15)
What happened: full `pi-preflight` runs exceeded 240 s with no output, and the audit pack's 600 s
GUARDS call timed out before any check result was printed. Per-check timing found `tools` — the
`pi-tool check` full twice-over pin suite — as the long pole, exceeding 240 s and its own 907 s
budget (last complete run 907 s), while a full run with ceilings took 234 s.
Cause: `check()` ran each check unguarded in-process and printed results only at the end, so one
slow/hung check (and any child it spawned) held the whole suite silent indefinitely; audit only
flagged generic guard-unrun, without naming a timeout.
Guard: `bin/pi-preflight` runs every check in its own process group with a per-check ceiling
(default 120 s, `tools` 60 s, env-overridable) and kills the group on timeout, printing each result
as it completes; timed-out checks fail with `timed out after Ns (per-check ceiling)`. Pinned by
`tests/pi-preflight.sh` `ceiling_guard`. `skills/audit/scripts/window.py` records `timed_out` on a
125/timed-out preflight, prints `UNREADABLE`, and adds `instrument:guard-timeout` (plus guard-unrun)
as a suspect; pinned by its selftest.

## INC-183 — a digest probe written in markdown backticks registered as a command that never ran (2026-12-15, task #959)

What happened: `bin/pi-research check` failed one topic of 27 — `harness-for-weaker-and-cheaper-models`
declared `probe: `$HOME/.pi/agent/bin/pi-tier --check`` while its claim record held the same text with
the backticks stripped, so the gate could not match them. Seven of 27 topics were in the same state:
six records stored the backticks verbatim, and `bin/pi-probe` runs a command through `/bin/sh -c`, where
backticks are *command substitution* — the outer shell ran the named command, replaced itself with its
stdout and ran that as a script, so `sh tests/pi-interlingua.sh` "survived" on rc 0 without its test
having been the thing that ran. Strip the backticks and one of them (`node design/audience.mjs selftest`)
turned out to be falsified: it only works from `~/Projects/overfit`, so the probe as declared could never
pass. Cause: the digest is markdown and the claim is shell, and nothing between them normalised the one
the other executes; a record was compared as a *string* to a declaration that had been reformatted.
Guard: `bin/pi-research` `parse_loop` strips backticks from the `probe:` field (the declaration is the
command), `bin/pi-probe add` strips them from every `--falsifier`/`--holds-if` and refuses one that is
only backticks, and both are pinned — `tests/pi-probe.sh` (a backticked probe is stored as `test -d /`,
a backtick-only probe is refused) and `tests/pi-research.sh` 2e (a backticked declaration passes the
gate and re-registers as executable text). All seven claims re-registered with `--force` and run green:
`pi-research check` = `gate: ok, 27 topic(s), 63 tangential topic(s) (need 54)`.

## INC-184 — a declaration raised over the served roof left 1024 tokens for an 8192-token answer (2026-12-15, task #964)

- **What**: the mentee answered the "your budget does not fit a 24576 roof" question by raising only
  `models.json` to `contextWindow: 32768` (live copy `/run/pi-host.fDrp15nk/memory/ventoy-pi/agent/
  models.json`, written 06:09:17Z), while `llama-server` still ran `-c 24576` and
  `/mnt/ventoy/pi-kit/pi-runtime.sh` still wrote 24576 in both places. Pi's trigger then sat at
  20480 estimated = 23552 real under a 24576 roof: 1024 tokens of answer room against an 8192 cap,
  so every post-compaction turn is clamped toward one token (INC-169's starved turn) and live had
  already climbed to 15,738 real, above the 14,132 the served roof should have compacted at.
- **Cause**: `mentor/health` named the skew and judged the budget two ways, but had no rule for the
  answer room *at the compaction point*: `budget_of` checks reserve vs window and reserve vs the
  output cap on the two roofs separately, and `trigger-unreachable` only speaks when the real
  trigger is at or past the roof. A trigger 1024 below the roof passes all three.
- **Guard, and it runs**: `mentor/health` emits `trigger-room:<room>-under-served-<window>-below-
  maxTokens-<cap>` whenever `served - real(trigger) < maxTokens`, and `mentor/watchdog` routes it
  under the `budget-bad` key (one text a day, no second row for one fact). Pinned by
  `tests/mentor-health.sh` 3e (the 32768-over-24576 case is named, a 9267-of-8192 case is silent)
  and `tests/mentor-watchdog.sh` 2i (a lone `trigger-room` line is spoken, not dropped). Both
  suites run twice with identical output (83 and 30 checks). Live output now reads
  `trigger-room:1024-under-served-24576-below-maxTokens-8192` beside the skew.
- **Not mine to change**: the mentee's `models.json`, `-c` and launcher are its own configuration —
  the coaching question (key `window-skew`) stays queued until `mentor/health` stops naming the skew,
  and it names both repairs and what to read after a restart.
- **Lives in**: `mentor/health`, `mentor/watchdog`, `tests/mentor-health.sh`, `tests/mentor-watchdog.sh`.

## INC-185 — three pins read the live host, so the publish gate went red on a box it was itself loading (2026-12-15, job j70473758, tasks #969/#965)

- **What**: `bin/pi-tool check` failed three pins at 15:06Z — `pi-admit` (rc=3, three checks),
  `pi-spend-audit` ("nondeterministic output") and `pi-percolate` (unmitigated weight 0.169 ->
  0.184). Nothing had changed in the tools: two were live-state readings and the third was a
  classification gap. The completion event sat UNSEEN, which is what opened this task.
- **Cause**: `tests/pi-admit.sh`'s slot fixture set only `max_held`/`load1_per_thread` and left
  `io_some_avg10: 40`, `cpu_some_avg10: 85`, `mem_full_avg10: 60` at their defaults, which measure
  the *host*; the gate's own grader load pushed the first `acquire` into DEFER and the budget and
  release checks cascaded off it. `tests/pi-spend-audit.sh` compared two readings of a live tree
  the rest of the harness was still writing, so one landed call read as the tool being
  nondeterministic. `pi-percolate` counted three runtime records as unmitigated single points:
  `falsify/relations.jsonl` (the hash of the git-tracked `falsify-relations.json`), `falsify/claims`
  (one file per claim, evidence in `falsify/log.jsonl`) and `text/decision-asks-ack.jsonl` (the ack
  ledger, whose loss re-shuts the gate loudly).
- **Guard, and it runs**: every pressure gauge in the admit fixture is switched off, so that half
  pins the slot budget alone; spend-audit stability is pinned on a frozen fixture with
  `PI_SPEND_NOW` held still; `mitigation()` classifies the three records `rebuildable` with the
  writer named, and `tests/pi-percolate.sh` has a case for each. `pi-tool check` is green on all
  three (run1/run2 identical) and `pi-percolate check` reads `f_P bridge=0.04 random=0.095
  fragility=2.38x`.
- **Lives in**: `tests/pi-admit.sh`, `tests/pi-spend-audit.sh`, `bin/pi-percolate`,
  `tests/pi-percolate.sh`.

## INC-186 — four p1 rows for one unchanged fact, because `done` closed a row whose own gate was red (2026-12-15, tasks #949/#964/#970/#974)

- **What**: `mentee budget-bad` was filed as a fresh priority-1 bug on 2026-12-12 (#949), 12-14
  (#964), 12-15 morning (#970) and again at 17:26Z (#974) for one unchanged triple — declared
  32768, reserve 12288, server `-c` 24576, so compaction lands at 23552 real and each answer after
  it is clamped to 1024 of its 8192 cap. The gate (`mentor/health --budget`) exited 1 the whole
  time; each session closed its row anyway, and `pi-agenda done` had no opinion about it.
- **Cause**: a `gate:` ref is only read one way — `pi-agenda lint` closes/fails the row when the
  gate passes. Nothing refused the opposite: `cmd_mark` wrote `status='done'` for any id, so the
  fact was deleted from the queue while its cause stayed on the mentee's disk. The watchdog then
  re-filed the same fact inside the hour, correctly, because nothing owned it any more.
- **Guard, and it runs**: `cmd_mark` refuses to close a task whose `gate:` command still exits
  non-zero, naming the command; the fact can only move to another owner (`--superseded-by N`,
  which must carry the identical gate and still be open) or the ruler can be retired with
  `--gate-wrong FACT`, which requires a checkable fact and rewrites the ref to `gate-wrong:` so
  lint stops grading work by a command that measures nothing. Pinned by 9 checks in
  `tests/pi-agenda.sh` (95 ok, run twice, identical): red gate refused, row stays open, duplicate
  closes against its owner, a dead supersede and a bare wish both refused. Live: `pi-agenda done
  974` now exits 1 and prints the command. That row stays open because the fix is the mentee's.
- **Lives in**: `bin/pi-agenda` (`gate_block`, `cmd_mark`), `tests/pi-agenda.sh`.

## INC-187 — a selftest rendered a measured wall into its golden output, so the suite failed twice for one line (2026-12-15, task #976, jobs j70473758 / j24645523)

- **What**: `bin/pi-done --selftest` printed the *measured* elapsed time of its `sh -c "echo hello"`
  fixture (0.1s on one run, 0.6s on the next) into two case details — `status: a job with a result
  reads finished with its rc` and the notify selftest's captured `['ok unit test job · 0.6s']`.
  `pi-tool check` runs every pin twice and diffs, so it reported `nondeterministic output` and the
  whole 40-minute suite went red. Two detached jobs (2392 s, 2787 s) and two p1 sessions were spent
  on one interpolated float.
- **Cause**: the selftest already scrubbed the *timestamp* (`<ts>`) because that variance had bitten
  it before, but the wall is a second, independent measurement with no scrub and no assertion —
  nothing in the test said "this value is measured and here is its allowed shape", so it rendered
  raw and the diff did the asserting instead.
- **Guard, and it runs**: the value is now asserted as a measurement first (`float`, 0..600 s, its
  own case) and then pinned to a fixed 0.5 s by `pin_wall()` before any renderer reads it, so the
  golden output is stable without pretending the wall is constant. The class guard is `pi-tool
  check`'s two-run diff, which is what caught it; the rule it now enforces is *a selftest's rendered
  output must assert a measured value and then pin it — never print it raw*. Verified: two
  `--selftest` runs byte-identical (106 ok, 0 FAIL), `pi-tool check pi-done` exit 0, and the three
  tools the previous job also named (`pi-admit`, `pi-percolate`, `pi-spend-audit`) each exit 0.
- **Lives in**: `bin/pi-done` (`pin_wall` in `selftest`), `INCIDENTS.md`.

## INC-188 — a test's label was chosen by the if-branch, so a green suite failed on a fast journal (2026-12-15, task #977, job j96148874)

- **What**: `tests/pi-cadence.sh`'s live-row case printed `live row: an unread clock says UNMEASURED,
  not lateness` or `live row: a read clock measures the rows` depending on whether `journalctl
  --list-boots` answered within the tool's timeout *that run*. Both branches are the contract and
  both passed; the two runs differed only in the label, so `pi-tool check`'s two-run diff failed the
  whole suite. Second regression of the same shape (task #237 fixed it once and the comment above the
  block still claimed "prints one fixed label" while the code printed two).
- **Cause**: the fix was a comment asserting a property nothing enforced. A label emitted inside an
  `if`-branch is nondeterministic output on identical input by construction, and neither `pi-tool
  check` (intermittent — it needs the host mood to flip) nor `pi-tool lint` (no rule for it) could
  refuse a new one.
- **Guard, and it runs**: `bin/pi-tool lint`'s `branch-label` rule flags any `check` whose label text
  differs between the then- and else-branch of one `if/else`; `pi-preflight tools` runs `pi-tool
  lint --quiet` and blocks on it. The branch now decides a 0/1 value printed under one fixed label.
  Verified: the rule reports the pre-fix block (line 179) and nothing else in the tree (tests/ and
  bin/, 110 paths), two fixtures in `pi-tool --selftest` (branchy=flagged, fixed=clean, rc 0); six
  identical `tests/pi-cadence.sh` runs byte-identical; `pi-tool check pi-cadence` exit 0.
- **Lives in**: `bin/pi-tool` (`branch_labels`, lint rule 3, selftest cases), `tests/pi-cadence.sh`,
  `INCIDENTS.md`.

## INC-189 — a decision record could be born overdue, and every close note was silently dropped (2026-12-15, task #966)

- **What**: record 15 ("gap-band gate", dated 2026-12-14) carried `review-by: 2026-01-15`, eleven
  months *before* its own record, so it was born 334 days overdue and the publish gate was red from
  the second it was written. Separately, `pi-decide close --note` stored `outcome` in the dict but
  `render()` iterated `FIELDS`, which did not name it, so every close note ever passed was dropped
  on write — the re-measurement evidence for records 1, 2, 3 and 15 had no home on disk.
- **Cause**: `validate()` checked that `review-by` parsed as a date, never that it fell after the
  record's own date; `FIELDS` was the render allowlist and the parse/validate contract at once, and
  `outcome` was added to the close path without being added to it. A round-trip test in `selftest`
  compared a record that had no `outcome`, so the loss was invisible.
- **Guard, and it runs**: `pi-decide new` refuses a review-by on or before the record date (live
  check: dummy record with `--date 2026-12-15 --review-by 2026-01-15` exits 2, DECISIONS.md
  byte-identical); `outcome` is an optional render field, and `selftest` now closes a record with
  `--note selftest` and fails if `- outcome: selftest` is absent from the file. 20/20 selftest cases
  pass (the born-overdue case is new). Closing a record also retires its `pi-probe` claim, so a
  resolved decision cannot turn the weekly publish red a week later (that one cost four claims in
  `pi-probe due`, three of them research and still open as task #967).
- **Lives in**: `bin/pi-decide` (`validate`, `FIELDS`, `retire_probe`, `cmd_selftest`), `INCIDENTS.md`.

## INC-190 — three research probe claims sat past review-by until the publish gate saw them (2026-12-15, task #967)

- **What**: `pi-probe due` reported 3 survived research claims (Hutter Prize, Knuth explore, Knuth
  verifier) whose review-by was 2026-12-13, and the only thing that noticed was the weekly publish
  gate — two days late and up to a week from a run of `pi-preflight probe`.
- **Cause**: nothing examined a claim's review date on its own cadence. `pi-probe due` existed but
  ran only inside `pi-preflight probe`; no agenda row called it, so the first observer was the
  publish path (1d status / 7d publish), and a due set waited for it.
- **Guard, and it runs**: agenda obligation `probe-review` (1d, exec `~/.pi/agent/bin/pi-probe due`)
  — its failure files a priority task naming that command, so due claims are worked the day they
  come due. All three claims re-ran and survived on 2026-12-15 (head F1 0.696 vs 0.55; pi-delegate
  suite 0; verifier report 0), review-by advanced 7 days, `pi-probe due` exit 0, `pi-preflight
  probe` ok, and the row's first run reports "claims: 33 recorded, none due".
- **Lives in**: `bin/pi-agenda` (obligation `probe-review`), `bin/pi-probe`, `INCIDENTS.md`.

## INC-191 — the linter failed on its own source, so its own noise hid a new violation (2026-12-15, task #973)

- **What**: `pi-tool lint` reported 3 errors in `bin/pi-tool` — `dead-pragma` plus two `polling-loop`
  waits (lines 784/804, the selftest's own fixture strings). `pi-tool check pi-tool` was green the
  whole time, so a fourth violation in that file would have been read as "the known three".
- **Cause**: the file's `pi-tool: allow-file` pragma sat at line 27, four lines past `HEAD_LINES`
  (25) — the exact class INC-138 fixed in `pi-done` on 2026-12-05, repeated in the tool that owns the
  rule. Because the pragma was invisible, `_shell_files` did not exempt the file and linted it in
  full, so the strings its own selftest writes were blamed instead of the pragma.
- **Fix**: the pragma moved into line 3 of the header (reason widened to name the prose and fixtures
  that quote the pragma syntax — `bin/pi-tool` documents the rule, so it can never be linted
  raw), and `pi-tool selftest` in the usage list — a subcommand that does not exist — became
  `pi-tool --selftest`.
- **Measured here**: `bin/pi-tool lint` → 0 errors, 19 warnings, 110 paths (was 3 errors);
  `bin/pi-tool lint bin/pi-tool` → rc 0; `bin/pi-tool check pi-tool` rc 0; `bin/pi-tool --selftest`
  rc 0; `bash tests/pi-tool.sh` → 6 ok. Negative control: with the pragma moved back below line 25
  the same three errors return at 1/784/804, rc 1 — so the pin's count is the real cause, not luck.
- **Guard, and it runs**: `tests/pi-tool.sh` now pins both halves — `bin/pi-tool lint bin/pi-tool`
  exits 0, and a copy with the pragma stripped reports exactly 3 errors, so a genuine polling loop
  added to the tool's own code changes that count and fails the pin (the exemption cannot quietly
  swallow a new defect).
- **Lives in**: `bin/pi-tool` (header pragma, usage list), `tests/pi-tool.sh`, `INCIDENTS.md`.

## INC-192 — an append-only log outgrew the publish cap, so the gate failed on a clock (2026-12-15, task #963)

- **What**: `pi-publish.service` failed every hour from 2026-12-13 with the same line —
  `BLOCK: agent/INCIDENTS.md is 51x KB (> 512 KB)` — nine red units, no publish for 4.3 d, and the
  weekly-publish task sat open with the journal tail as its only symptom.
- **Cause**: the log is append-only by design and grew ~2 KB/day; the per-file cap is a hard
  refusal, so a file that only ever grows was always going to cross it. Nothing ran to bound it,
  and the first evidence was a failing timer rather than a check.
- **Guard, and it runs**: `bin/pi-incidents rotate` moves the oldest entries into
  `incidents/INC-<lo>-<hi>.md` (each ≤ 250 KB, live file ≤ 200 KB) and `bin/pi-publish` calls it
  before it scans, so the cap can no longer be reached by growth alone. `bin/pi-incidents check`
  refuses a log that dropped or duplicated an entry (identity is the heading line, because INC-39,
  118, 127 and 139 each name two incidents), `pi-preflight`'s `incidents` check runs it, and
  `tests/pi-incidents.sh` pins no-loss, idempotence, the reused number and the baseline ratchet in
  `tests/incidents-baseline.json`. `pi-guardclass`, `pi-percolate` and `pi-review` read the
  archives too, so a rotated entry's guard is still checked.
- **Lives in**: `bin/pi-incidents`, `tests/pi-incidents.sh`, `tests/incidents-baseline.json`,
  `bin/pi-preflight` (`incidents`), `bin/pi-publish` (rotate before scan).

### Archives

Older entries, rotated out so this file stays readable and publishable (`bin/pi-incidents rotate`):

- `incidents/INC-007-100.md` — INC-7 to INC-100, 95 entries
- `incidents/INC-101-118.md` — INC-101 to INC-118, 18 entries

## INC-193 — a verdict keyed by the task hash judged a re-run it never saw (2026-12-19, task #982)

- **What**: `task_sha` hashes the task TEXT, so re-dispatching the same text (a probe, a retry, a
  parallel panel) made several dispatch rows share one identity. Two rows for `802848469d16` and
  four for `6512b2dad0af` each had one verdict; `backlog` read 0 unverified while half those
  outputs were never checked, and the posteriors counted them as verified. The 2026-12-06 fix
  stopped one verdict claiming all duplicate rows but left the sha as the join key, so the backlog
  still treated every row of a judged sha as judged.
- **Cause**: identity was derived from content (the task text) instead of the dispatch event. A
  verdict row carried only `task_sha`, so there was nothing else to name.
- **Fix**: every dispatch row carries `run_id` (`delegate-<pid>-<ts>`, `window-<id>`,
  `local-<pid>-<ts>`, `sub-<mode>-<ts>-<i>-<rand>` from the extension); a verdict carries the
  `run_id` it judged and `verdict --run` names exactly one row. `--sha` now advances to the newest
  dispatch of that text still without a verdict instead of re-judging the same one. `claimed()` is
  the one join: `posteriors`, `report --agreement`, `flow`, `expire`, `backlog` and `reconcile` all
  read it. Legacy rows (no `run_id`) keep the v4.7 join so history reads as recorded. The
  extension also stores the whole task instead of `task[:200]`, so a criterion quoted from an
  ACCEPTANCE clause past char 200 is checked, not recorded `criterion_unchecked`.
- **Measured here**: `tests/pi-delegate.sh` passes 2/2 identical runs (0 FAIL); a fresh headless
  `pi` dispatch through the edited extension wrote `run_id sub-single-mxpoteml-0-1c2c00bd` and the
  full 67-char task; `bin/pi-tool check pi-delegate` rc 0; `bin/pi-docs-drift check` 0 drift. Live
  backlog after the fix: 7 unverified of the historic duplicates it used to call 0 — the reported
  rows are real (their individual outputs were never checked), not a new artefact.
- **Guard, and it runs**: the identity is generated per dispatch, so a re-run cannot inherit a
  verdict by construction; `tests/pi-delegate.sh` pins two runs of one sha, the legacy duplicate,
  the exhausted-sha refusal and a criterion past char 200 in the same suite
  `pi-tool check` runs twice and diffs.
- **Lives in**: `bin/pi-delegate` (`claimed`, `cmd_verdict`, `run`/`record`/`local` rows),
  `extensions/subagent/index.ts`, `tests/pi-delegate.sh`, `delegation/README.md`,
  `delegation/policy.md` v4.8.

## INC-194 — `--ref` silently ate the `--gate`, so the same sweep was filed three times (2026-12-16, task #978)

- **What**: the audit converted its `repo:dirty` suspect into a task on three consecutive scans
  (#954 among them). Every one of them was filed as `--ref audit --gate "<command>"`, and every one
  of them stored `ref=audit` with no command in it, so when another session swept the 69 paths
  nothing could tell: `pi-agenda lint` only re-runs a `gate:` ref, so the row sat open, the next
  scan measured the same dirt (or the closed one), and filed the same job again.
- **Cause**: `ref` is one column and the insert did `ref = args.ref or "gate:" + args.gate`. Passing
  both was legal, and the gate lost the race silently.
- **Fix**: `add-task`/`bug` refuse the pair (exit 2, naming `--source` as the flag that keeps the
  origin). The pack now prints the exact filing line for `repo:dirty`, gate included, so the next
  audit cannot file it gateless; when a row with that gate is already open it prints the id instead.
  The gate itself is `skills/audit/scripts/window.py dirty` — **not** `git status --porcelain`, which
  exits 0 on a dirty tree and would make lint call a freshly filed task stale. It counts what the
  REPO section counts (uncommitted paths outside generated exports) and exits 2 when git cannot
  read the tree, so it is never green by accident.
- **Guard, and it runs**: `window.py selftest` (run by `pi-preflight audit pack` on every publish)
  pins clean=0, modified=1, generated-export-only=0, unreadable=2 and that the printed hint carries
  `--gate` and `--source` and no `--ref`; `tests/pi-agenda.sh` pins the refusal, its message and
  that no task was written. Both run twice and diff.
- **Measured here**: selftest 37/37 ok; `tests/pi-agenda.sh` 98 ok, 0 FAIL, two runs identical; a
  clean fixture through `pi-agenda`'s own `gate_passes` returns `(True, 'exit 0')` and the live
  dirty tree returns `(False, 'exit 1')`.
- **Lives in**: `bin/pi-agenda` (`refuse_ref_and_gate`), `skills/audit/scripts/window.py`
  (`real_dirt`, `dirty`, `filing_hint`), `tests/pi-agenda.sh`, `skills/audit/SKILL.md`.

## INC-195 — a Pages 200 was read as a deploy, so two pushes were never live (2026-12-16, task #985)

- **What**: `main` reached b3f3372 while GitHub Pages still served 34aba3a, 19 h old; 0f78a5e and
  7195737 never got a build, so #981 and the audience week were committed but not reachable. The
  daily loop's step 6 verified the push with `curl` and accepted HTTP 200 — which the stale build
  answered happily.
- **Cause**: the check asserted *a page answers*, not *this tree answers*. GitHub Pages builds
  asynchronously and silently skips/drops a build; a 200 from a 19-hour-old artifact is
  indistinguishable from a fresh one without asking the builds API and hashing the files.
- **Fix**: `design/pages.mjs` waits (backoff, ≤5 min) for the newest `pages/builds` entry to name
  `HEAD`, then compares sha256 of every served `docs/grove/` file with the blob at `HEAD`. Exit 1 on
  a stale/errored build or a file mismatch, 2 when it cannot measure. `design/DAILY.md` step 6 and
  `design/PLAN.md` step 5 call it; a red check forbids the "shipped" text and files the bug with the
  stale sha and its age.
- **Guard, and it runs**: `design/pages.test.mjs` pins six verdicts (fresh passes; older build,
  errored build, unpushed HEAD, one changed file and one missing file all fail), and step 1 runs it
  before every daily change. Measured live 2026-12-16: against HEAD b3f3372 it returned
  `OK — build b3f3372 is live, 6 files match`; the pushed guard itself (469b298) was then confirmed
  live the same way.
- **Lives in**: `~/Projects/overfit/design/pages.mjs`, `design/pages.test.mjs`, `design/DAILY.md`,
  `design/PLAN.md` (commit 469b298).

## INC-195 — mentor messages went to tty1 while pi ran on pts/1 (2026-12-16)

**What happened.** Task #980's coach question sat in `mentor/state/next-instruction` from 2026-12-15
10:24 (61,061 s) with `mentor/health` reporting `instruction-stale`. The queue was not the only cause:
`mentor/type` injected into `/dev/tty1`, but the mentee's live pi was on `/dev/pts/1` (pid 179916,
`ps -o tty=`), and `/dev/tty1` held a bare shell (`ubuntu` prompt, `S+`) nobody reads. Every "delivered"
message since the mentee moved into its pi session on a pty was written into an unread terminal.

**Cause.** The target tty was a constant (`/dev/tty1`) frozen when pi ran on the console; nothing
re-read the mentee's process table, so the channel silently changed destination the first time pi ran
under a pty (or under a different session).

**Guard**: `mentor/type` now resolves `pi_tty()` from the mentee's `ps -eo tty=,args=` (verified
2026-12-16: prints `pts/1`), passes `TTY_TARGET=/dev/pts/1` to the mentee's remote `~/mentor/send.sh`,
and prints `[tty=… ]` on every send so the destination is in the log. `TTY_TARGET` stays the override,
`/dev/tty1` the fallback. The local file that runs this is `mentor/type`.

**Residue.** The 662-byte question was hand-delivered as a steering message to `/dev/pts/1`
(recorded in `state/typed.log`). The edit itself is the mentee's: served `-c 24576`, declared 32768,
launcher 24576, 29 compactions.

# Incidents and their guards

Rule: **every failure gets a guard, not just a fix.** An entry is closed only when the guard is
something that runs (a check, a test, a refusal) or a rule that is loaded every session. A fix
without a guard is a promise, and promises are what failed the first time.

Format: what happened → root cause → guard → where the guard lives.

## INC-196 — a session asking for the bug list filed a p1 bug called "list" (2026-12-16, task #986)

- **What**: at 13:20:21Z a session working #984 ran `bin/pi-agenda bug list` (meaning: show me the
  bugs, stderr hidden). `bug` takes a required positional title, so it filed bug #986 "list", p1,
  due in 3 days — and the task loop opened this session for it an hour later.
- **Cause**: the filing verb has no idea that `list`/`ls`/`show` are questions a reader asks. The
  same shape as `add-task list`: a mandatory title argument turns a listing verb into content,
  and the row is indistinguishable from a real report (no notes, no ref).
- **Fix**: `asks_for_listing()` in `bin/pi-agenda` — a title that is exactly `list`, `ls` or `show`
  is answered instead of filed: `bug list` prints `cmd_bugs`, `add-task list` prints `cmd_show`,
  both exit 0 with one line on stderr saying so. Longer titles are untouched, so a real defect
  called "list is empty after restore" still files.
- **Guard, and it runs**: `tests/pi-agenda.sh` pins both verbs — after `ag bug list` no bug titled
  "list" exists, and after `ag add-task list` no task row titled "list" exists. Measured
  2026-12-16: 100 ok, 0 FAIL, two runs identical.
- **Lives in**: `bin/pi-agenda` (`asks_for_listing`, `cmd_bug`, `cmd_add_task`), `tests/pi-agenda.sh`.

## INC-196 — an MKL SIGILL read as "--max-wall did not refuse" (2026-12-18, task #1029)

**What happened.** The `guards-run` row failed with `FAIL errclass 100.4s FAIL: --max-wall did not
refuse (rc=132)`. rc=132 is SIGILL, not a refusal: dmesg names the fault —
`laya-label trap invalid opcode ip:...beb9f3 in libtorch_cpu.so` — the AVX-512 `sCos` kernel,
though laya-label has assigned `MKL_ENABLE_INSTRUCTIONS=SSE4_2` since 2026-12-01. It did not
reproduce in four reruns (the guard exited 0 each time), so the crash is intermittent and the test
had no way to name it.

**Cause.** The pin was an in-process `os.environ` assignment (after CPython startup), which MKL
honours in almost every run but evidently not all; whichever layer wins, the death arrived at the
test as a bare rc and was diagnosed as a broken `--max-wall`.

**Guard.** `bin/laya-label` now re-execs its work in a child with `MKL_ENABLE_INSTRUCTIONS=SSE4_2`
in the process environment *before the interpreter starts*, and retries once if the child dies on
SIGILL, keeping the prefix it wrote (`LAYA_LABEL_SIGILL_ONCE=1` is the test hook). `tests/errclass.sh`
pins the retry: a forced SIGILL must still exit 3 with 2 rows kept. Measured 2026-12-18: the whole
pin green (`coverage 98.9%, gold 20/20, deterministic, laya-label resumable, SIGILL retried`).

## INC-197 — seven dispatches whose verdicts existed could never be judged (2026-12-16, task #993)

- **What**: `pi-delegate backlog` reported 7 unverified dispatches for weeks (oldest 25.8d) and the
  weekly row kept filing a task for them. Five of the seven had verdict rows already, one per row of
  their sha; the ledger still read them unverified, and each new verdict on a sha made the count
  *worse* (3 rows for one sha while 4 verdicts existed for it).
- **Cause**: `claimed()` joined pre-`run_id` rows with "the newest verdict claims the newest dispatch
  at or before it". Only `vs[-1]` was considered and it always took the newest row, so N legacy rows
  needed N verdicts that the join could not distinguish: each new verdict stole the previous claim
  and reopened the older row. A sha with more than one pre-run-id dispatch was undrainable — the
  backlog could only be closed by `expire`, which the policy forbids as a row.
- **Fix**: walk a sha's legacy verdicts oldest-first and give each the newest *still unclaimed* row at
  or before it — one verdict per row, the row a parent could have seen when it wrote it.
- **Guard, and it runs**: `tests/pi-delegate.sh` pins the new half ("two legacy rows of one sha are
  two unverified dispatches" → "a legacy verdict closes one of them" → "a second legacy verdict
  drains the sha") beside the old one; suite measured 2026-12-16: all checks passed. Live ledger after
  the fix: 0 unverified dispatches in 30d and in 400d.
- **Lives in**: `bin/pi-delegate` (`claimed`), `tests/pi-delegate.sh`.

## INC-197 — the commit guard called every pi-map failure "MAP.md is stale" (2026-12-19, task #1046)

**What happened.** Three stray files named `0`, `1`, `3` (18 lines of `accept-ran`, residue of a
session's manual run of the `mkaccept` stub) sat at the agent root. `bin/pi-map --check` failed
correctly — `FAIL undocumented: 0/1/3` — but `bin/pi-commit-guard.py` flattened any non-zero
`--check` into `MAP.md is stale (…) — run bin/pi-map --write and stage MAP.md`. Regenerating and
staging MAP.md changed only the fingerprint, and the next commit was refused for the same reason.

**Cause.** One message for three different findings. `--write` clears a stale fingerprint; it cannot
clear an undocumented top-level path, an empty dir or an orphan tool, because those live in the tree
and in `map.json`, not in the rendered index. The guard read the first line containing "FAIL" and
assumed the one remedy it knew.

**Guard.** `map_problems` partitions the `FAIL` lines: MAP.md findings keep the `--write` message,
everything else is reported verbatim with `(bin/pi-map --write cannot clear this)`, and the hint
block says the same. `tests/pi-commit-guard-map.sh` pins it against a stub `pi-map`: an undocumented
path is named and is *not* called a stale MAP.md, a stale fingerprint is, a mixed failure reports
both once each, and an unparsed failure invents no stale message.

**Measured.** 2026-12-19: the three files removed (content was `accept-ran` only), `bin/pi-map
--write` → `ok map covers 39 areas, 111 tools, 28 skills; MAP.md fresh`, `--check` rc 0. Against the
old payload, `map_problems` now prints `pi-map --check: undocumented: 9 — … (bin/pi-map --write
cannot clear this)` beside the stale line. `tests/pi-commit-guard-map.sh` 8/8 ok; `pi-map --selftest`
all cases passed.

## INC-198 — `ps pcpu` (a lifetime average) called an idle server contention and bought two p1 tasks (2026-12-16, tasks #1002, #1003)

- **What**: the watchdog filed p1 "stale 2nd llama-server (23258, Dec-12, 188% CPU) contends with live
  49841 (375%) -> 1.1 tok/s, turn stalled 39min", and the next session filed #1003 with the same claim.
  Measured 2026-12-16 22:2xZ: pid 61359 on 23258 was `state=S` with a `/proc` delta of **0 ticks over
  5 s = 0%**, and pid 304239 on 49841 held 290-410% of 8 cores on its own. The 187% was `ps -eo pcpu`,
  the average over its 116 h lifetime, not load now. The box also had 22.4 GB `MemAvailable` and no
  swap, so the duplicate's 18.9 GB RSS cost nothing that turn.
- **Cause**: `mentor/servers` read `pcpu` from `ps` and treated "more servers than launchers" as
  contention. `pcpu` never decays, so a server started Dec-12 and idle since rendered identically to
  one spinning a generation, and the tool's own docstring (`--gate` "exit 0 only when at most one
  server") described an argument the code never parsed.
- **Fix**: CPU is a measured `/proc/<pid>/stat` utime+stime delta over `SERVERS_WINDOW` (3 s) in one
  ssh round trip; each row carries port, state, RSS and age, and the port and alias come from the
  process's own `--port`/`--alias` (the `sudo setsid nohup` wrapper is skipped, `ss` mapping dropped).
- **Guard, and it runs**: `--gate` is real — 0 = at most one server, 1 = **two or more** servers above
  `SERVERS_BUSY` at once (real contention), 3 = a duplicate idle server, which prints "not mine to
  kill: tell the mentee (boundary 2026-12-11): do not file a task for me". `tests/mentor-servers.sh`
  replays the captured 2026-12-16 snapshot (asserts `cpu=0%` and that no lifetime average returns),
  the two-busy case (exit 1) and the single-server and unreachable cases; 11 checks, PASS on two runs.
- **Lives in**: `mentor/servers`, `tests/mentor-servers.sh`.

## INC-199 — a gate the agenda will not execute kept its row open after the fact arrived (2026-12-17, task #961)

- **What happened**: #961 was filed on `gate:ssh … "sudo python3 /tmp/health.py" | grep -qx
  "window_served=32768"`. At 00:2xZ the condition was true (`window_served=32768`, `window_launch=32768`,
  `launch_declared=32768`, `budget=ok`, server pid 316222 `-c 32768`), but `done` refused the closure
  with "its gate still fails (not a single command)": `gate_passes()` skips any ref holding `|` (or
  `;`, `&`, `>`, a backtick, `$(`) because it runs one command, never a shell. Lint reads the same
  refusal as "no evidence" and stays silent, so the row could never be green and could never be
  reported stale — an immortal gate, and the loop's only recourse was `--gate-wrong`.
- **Cause**: `add-task`/`bug` stored whatever `--gate` text arrived. A pipeline is a perfectly good
  sentence and a perfectly unusable gate, and nothing at filing time said so.
- **Fix**: `refuse_ref_and_gate()` refuses a gate containing a shell operator and names the way out
  (put the test in a script, gate on the script). #961's ref was rewritten by measurement to
  `gate:mentor/health --budget`, which is one command, exits 0 now and 3 on an unreachable mentee.
- **Guard, and it runs**: `tests/pi-agenda.sh` files `--gate "bin/fail-prog | cat"` and asserts exit 2,
  the words "one command", and that no row was inserted; the whole suite passes (run 2026-12-17).
- **Lives in**: `bin/pi-agenda` (`refuse_ref_and_gate`), `tests/pi-agenda.sh`.

## INC-200 — a review row that reported overdue claims and never ran them (2026-12-17, task #1007)

- **What happened**: the daily `probe-review` row ran `pi-probe due`, which lists claims past
  `review_by` and exits 1 — and runs nothing. Five claims (`ordering-source-vs-reverse`, two
  `comment-deletion-ratchet`, `transcripts`, `local-capability-amplification`) had sat past
  2026-12-16 since their last run on 2026-12-10; the row could only ever file a p1 task saying
  "run the probe or drop the claim", and the p1 task repeated itself instead of reviewing.
- **Cause**: `due` was built as the *detector* for a check (`pi-preflight probe`), and the agenda row
  was given the detector as its command. A detector that a scheduler runs forever, whose output is
  only a complaint, is a loop with no actuator.
- **Fix, measured**: the five probes were run (`0 falsified, 0 error, 5 survived`, review_by moved
  to 2026-12-23), and `pi-probe run --due` now runs exactly the set `due` reports, exiting 0 when
  nothing is due, 1/2/3 exactly as a batch run does.
- **Guard, and it runs**: the row's command is now `exec:pi-probe run --due --timeout 300` (re-run
  2026-12-17: `ok (claims: 33 recorded, none due)`, strike cleared to 0), and `tests/pi-probe.sh`
  pins the four `--due` cases (none due, a survivor cleared, a name refused, a due error exits 2).
- **Lives in**: `bin/pi-probe` (`run --due`, `late_claims`), `tests/pi-probe.sh`, `agenda/schedule.json`.

## INC-200 — the backlog filer billed a fan-out before its own session could judge it (2026-12-27, task #1197)

- **What**: a four-persona scout panel finished at 10:23 EST and `delegation-backlog` (a daily
  `exec:` row, `pi-delegate backlog --quiet --file-task`) filed task #1197 for it ~35 min later:
  "4 unverified dispatch(es) ... oldest 0.1d". Nothing was wrong with the dispatches — all four
  replies were rubric-conformant JSON (one object, persona/a/b/more_fun/wanted/why/confidence,
  both engagement series 10 ints in 1-5) and the fold had already been used to rank A over B in
  #1172. The filer counted a dispatch as owed the moment it landed, so every fan-out bought a task
  even when the session that made it was still in its own 900 s window and could judge it.
- **Fix applied**: `--file-task` now files only dispatches older than `--min-age-h` (default 6,
  longer than a session wall plus its fold) and prints "all younger than 6h — the session that
  dispatched them can still judge them; not filing" otherwise; the report line is unchanged, so
  the count stays honest. All four rows were judged `pass` with the acceptance contract as
  `--criterion`; `pi-delegate backlog --days 30` now exits 0 with "0 unverified".
- **Guard, and it runs**: `tests/pi-delegate.sh` pins both halves — a fresh 0.0d row files no task
  under the default grace, and the same row files exactly one with `--min-age-h 0` (101 checks,
  exit 0). The same run exposed a date bomb in that file: the window fixture's timestamps were
  pinned at 2026-11-27, so on 2026-12-27 they were 30.5 days old and fell out of `--days 30`,
  failing "a window alone is not an actionable backlog"; the fixture now computes `ago(48)`.

## INC-201 — a guard counted alerts from a service a pause had stopped (2026-12-17, task #1012)

- **What happened**: the `guards-run` row failed twice in one run: `FAIL mentor-watchdog 63.2s`
  with `FAIL dedup: wanted 1 alert, got 2` and `FAIL age-varying verdict: 2 alerts, wanted 1`.
  Reproduced on a temp state dir: the runs produced `ALERT unreachable: …` and then
  `ALERT watcher-down: converse or its inotify stream is gone` — the second is legitimate, because
  `watcher_alive()` pgrep's for `mentor/converse` and `watch-sessions.py`, and the owner's pause
  (2026-12-16 16:35, `mentor/PAUSED`) stopped all three mentor units.
- **Cause**: three assertions in `tests/mentor-watchdog.sh` counted the watchdog's *whole* alert
  stream (`grep -c ' ALERT '`) while controlling only one of its inputs. The file was green only
  while the mentor units happened to be running, so a pause elsewhere in the system turned a dedup
  test red and named the wrong thing.
- **Guard, and it runs**: the test now starts two decoy processes (`exec -a` with argv[0] set to
  `mentor/converse` and `watch-sessions.py`) for its whole life and kills them on EXIT, so
  `watcher_alive()` is true whatever the host's mentor state; the total-count assertions keep their
  original meaning. Re-ran `bin/pi-tool guards --quiet --budget 285` 2026-12-17 06:25Z:
  `6 unowned guard(s) ran once in 122s of a 285s budget, 0 failed` (mentor-watchdog rc 0, 63.2 s).
- **Lives in**: `tests/mentor-watchdog.sh` (the `decoy` helper and its trap).

## INC-202 — a paused mentor's own watchdog reported the pause as a failure (2026-12-17, task #1013)

- **What happened**: `mentor/PAUSED` (owner text 2026-12-16 16:35) stopped and disabled the three
  mentor units, and `mentor/supervise` refuses to start them while the marker exists — but a manual
  or resurrected start of `mentor/watchdog` still ran its loop. With converse (correctly) down,
  `watcher_alive()` failed twice and it texted `ALERT watcher-down: converse or its inotify stream
  is gone` and filed a p1 row during the pause. `mentor/health` likewise kept ssh'ing to a paused
  mentee, so its verdict was a fact about the pause and not about the mentee.
- **Cause**: the marker was enforced in one script (`mentor/supervise`) and read by none of the two
  scripts the units actually execute. A pause is system state, not a property of the repair row.
- **Fix, measured**: all three scripts now check `PAUSE_FILE` (default `$HERE/PAUSED`) before any
  lock, state write, dispatch or ssh; `watchdog` and `converse` print `paused:` and exit 0 (no text,
  no slot, no bug row, no injected turn), `health` prints `paused:` and exits 3 so a gate stays open
  rather than closing a row on a pause.
  Reproduced after the fix: the task's own command on the live marker prints `paused: …`, rc 0, and
  leaves an empty state dir; `mentor/health` rc 3; `--budget` rc 3.
- **Guard, and it runs**: `tests/mentor-converse.sh` exports the same nonexistent seam so no check
  exits at the live marker; `tests/mentor-watchdog.sh` copies the real watchdog and points the seam at
  a marker it owns (rc 0, `paused:`, no state) with a no-marker negative control that runs the loop,
  and every other check exports `PAUSE_FILE=$tmp/nonexistent` so the live pause cannot silence them;
  `tests/mentor-health.sh` proves the early exit contacts no ssh and that `--budget` stays 3.
  All three mentor suites pass (2026-12-17: watchdog 35 checks, health, queue).
- **Lives in**: `mentor/watchdog`, `mentor/health`, `mentor/converse`,
  `tests/mentor-watchdog.sh`, `tests/mentor-health.sh`, `tests/mentor-queue.sh`,
  `tests/mentor-converse.sh`.

## INC-203 — a row I switched off was charged as scheduler lateness (2026-12-17)

- **What happened**: task #1014, `cadence-measure` filed p1: `peer-inbox 13.2m vs 10.0m (1.32x)`
  `skip 34/143`, `eto-hourly 65.5m vs 1h (1.09x) SKIP 4/23`. Both rows had been disabled on
  2026-12-16 from ~16:35 until ~22:21; the tick was right to skip them, the instrument was not:
  `pi-cadence` measured every slot of the window as owed and charged the 5.8 h hole to the row.
- **Cause**: two defects, one silence. `pi-agenda enable|disable` moved the DB and wrote nothing to
  `agenda/journal.jsonl`, so a hole in a row had no cause on disk; and `pi-cadence` had no notion
  of a row being off for part of its window (it only knew `enabled` in the present), so a deliberate
  off span had the same shape as a scheduler that missed 35 slots.
- **Evidence**: the committed `agenda/schedule.json` at 2026-12-16 20:27 and 20:33 exports
  `peer-inbox enabled 0, next_due 16:35` (4 h past due) and `eto-hourly enabled 0, next_due 17:14`;
  the 22:21 export has both back at 1. No journal row for either row exists between 16:35 and 22:21.
- **Guard, and it runs**: `pi-agenda` journals `disabled` and `enabled, next` on every toggle and
  `is_claim()` excludes them from run evidence; `pi-cadence --self-test` case `off_window` puts a
  6 h hole between a `disabled` and an `enabled` row and requires PASS (fails before the fix: the
  same journal without the pair reads FAIL), and the live tool prints the off span as `down`, the
  same arithmetic as the boot list and the sleep journal.
- **Lives in**: `bin/pi-agenda` (cmd_toggle, is_claim), `bin/pi-cadence` (off_windows, runs_by_id,
  --self-test).

## INC-204 — a measured answer sat 15 days because a completion task was priority 3 (2026-12-17, task #703)

- **What happened**: `pi-done` finished job `j73770540` (`618-lidblank-1800s`, rc 0, 1824 s) on
  2026-12-02 and filed the completion as p3 task #703. The job's own result — one 1800 s DPMS blank
  then unblank, no hang, X answering in 288 ms — is the answer to the last open arm of the
  2026-11-29 display-resume bisect. Nobody opened the task for 15 days; every session walked past it.
- **Cause**: age was a trigger only for priority 1 (`stale_p1`, 3 days). A p3 row could age for as
  long as the backlog was long, which is exactly backwards for a row whose evidence is already on
  disk: a completion task is not work to schedule, it is an answer waiting for a reader.
- **Guard, and it runs**: `stale_results()` in `bin/pi-agenda` — an open `source='pi-done'` task
  older than 2 days is shown under `## Unread completion results` in `render()` and makes
  `pi-agenda next` exit 2, the "work this first" signal. Measured live before the close: `next`
  printed `#703 (14d old)` and exited 2.
- **Evidence**: `forensics/display-resume-nouveau-loaded-longblank.log` (verdict line appended
  2026-12-17); the single `drm_kernel_warnings=1` is the known `nouveau … failed to create ce
  channel, -22` from the 11:27:41 modprobe, not a resume error.
- **Lives in**: `bin/pi-agenda` (`stale_results`, `render`, `cmd_next`), `tests/pi-agenda.sh`.

## INC-205 — a gate pair was voided by constants dated to a December suite (2026-12-17, task #710)
- **What happened**: the qwen3.7-flash gate measured 57/75 on the current suite (k=3), and
  `selfimprove/modelgate_record.sh` refused to record it twice over: it required exactly 66 results
  ("22-task suite", the Dec-1 size) and its `BASE` default was the Dec-1 run, whose `suite_sha` no
  longer matched, so `modelgate.py` voided the pair. The measurement existed; the recorder could not
  read it.
- **Cause**: a constant standing in for a measurement — suite length and the base half of the pair
  were both written down once and never re-derived.
- **Guard, and it runs**: `base_for()` in `selfimprove/modelgate_apply.py` selects the newest run by a
  different model with the candidate's own `suite_sha`, `arm_sha`, `policy_sha` and `reps`; the
  script's result count and section header come from that base run, and with no match it says the
  pair is half-measured and names the base to launch. Measured: `DRY=1 modelgate_record.sh
  qwen/qwen3.7-flash` paired it with `runs/20261210T182217-base` (suite b046e91, arm b57f6f, policy
  7bb2609) and printed REJECT; the recorded verdict is in
  `research/rr/cheap-model-probe-2026-11-29.md`. `selfimprove/selftest_modelgate.py` 10/10.
- **Lives in**: `selfimprove/modelgate_apply.py` (`base_for`), `selfimprove/modelgate_record.sh`.

## INC-205b — the same VOID came back through an inherited `BASE` (2026-12-17, task #1017)
- **What happened**: the Dec-17 qwen3.7-flash gate was launched for apply with an explicit
  `--base runs/20261201T162607-base` (a Dec-1 run, suite `c78d485c`, 22 tasks) and the record job
  was a shell that had that path exported as `BASE`. Both steps voided on `suite_sha` after the k=3
  measurement finished (job j44002554, 3976 s), and its `pi-done` FAIL sat unread as p1 task #1017.
  INC-205's `base_for()` was right and would have produced REJECT; an environment variable walked
  past it.
- **Cause**: the guard lived only in the default path. An explicit `--base` or an inherited `BASE`
  was never checked against the candidate's own suite/arm/policy/reps, so a stale path was trusted
  and only discovered by the VOID 66 minutes later.
- **Guard, and it runs**: `pair_ok()` in `selfimprove/modelgate_apply.py` checks a given base against
  the candidate on `suite_sha`, `suite_sha_at_end`, `reps`, `arm_sha`, `policy_sha`; the apply step
  falls back to `base_for(cand)` and names the substitution, and `modelgate_record.sh` ignores an
  inherited `BASE` that fails `pair_ok` and re-derives the pair. Measured live: `--base` Dec-1 with
  the Dec-17 candidate printed "grading against the matched base runs/20261210T182217-base" and
  REJECT (73/75 $0.2164 vs 57/75 $0.2914, +34.6%); the same `BASE` through the recorder printed the
  ignore line and REJECT; `selftest_modelgate.py` 10/10. The verdict is recorded once in
  `research/rr/cheap-model-probe-2026-11-29.md` (a duplicate section from the earlier session's
  manual append was removed).
- **Lives in**: `selfimprove/modelgate_apply.py` (`pair_ok`, `main`), `selfimprove/modelgate_record.sh`.

## INC-206 — a task's truth was read in an order its own SPEC never named (2026-12-18, task #793)
- **What happened**: `audit-mix-2` (suite `b046e91`) passed 1 of 3 base reps; the other two hit the
  240 s wall at 240.1 s and the cell read `budget_exceeded`. Both timed-out reps had written
  `n.txt=2087, ms.txt=19702208` four minutes before the wall and then kept re-checking; rep 1
  answered `2097 / 19966727` in 61 s. Three reps over byte-identical inputs (shard01/12 and
  exclude.txt md5-equal) cannot disagree by a rule: one of the two numbers is not derivable from them.
- **Cause**: `_audit_mix.py` computed truth in the generator's row order, but ships 12 shards dealt
  round-robin, so an id's `retry=1` line can land in an *earlier* shard than its draft. 82 ids (of
  186 with two lines) flip last-wins between row order and filename order: row order gives 2097, the
  files read in filename order give 2087. The SPEC said "the last line for an event id" and never
  named the order across shards, nor ruled out the timestamp, so 2087 was a defensible reading of
  the shipped inputs and 2097 was not reachable from them. The wall was never the problem — the
  passing rep was 4x under it, and the failing reps had their answer on disk.
- **Guard, and it runs**: truth is now derived by `answers_from_files()` — a read of the emitted
  file text in the SPEC's stated order — so the shipped numbers cannot disagree with the inputs;
  the SPEC names filename order and says the timestamps are not an ordering key; and
  `selftest.py`'s `check_truth()` re-reads every shard-class task with an independent awk reader and
  fails the task on drift. Measured: `selftest.py --guard-selftest` reports DRIFT for the old
  row-order truth (2097) and ok for the shipped one; `selftest.py --task audit-mix-2` good->PASS
  tol->PASS bad->FAIL; one live rep `runs/20261218T092302-base` PASS 22.2 s $0.0015 (suite_sha
  df2d4790, 10x under the wall).
- **Lives in**: `selfimprove/suite/fixtures/_audit_mix.py` (`answers_from_files`, SPEC text),
  `selfimprove/selftest.py` (`AWK_TRUTH`, `check_truth`, `--guard-selftest`).

## INC-207 — "Permission denied (publickey)" was a replaced host key (2026-12-18, task #1033)

**What happened.** #1033 was filed as "the mentee box answers :22 but refuses the mentor key —
authorized_keys must be reinstalled on their side". Measured today before acting on it: the host at
192.168.1.173 presents `SHA256:YTN7eQ8PbDA5ioFvcSNAoIOIk55MEA7c7RElwbG0uuQ` where the recorded key
was `SHA256:XDPAVPxrb5LW/kT+B9jVfE+a+j7tWoUa5rYU+MP6a1A`, sshd reports OpenSSH 10.6, the stored
account password in `pass mentor/host` is refused, and a /24 sweep found no host offering the old
key. That is a reinstall or a different machine at that address, not a deleted authorized_keys
line — re-appending my public key would have failed exactly the same way.

**Cause.** The only instrument was `ssh … true`, whose failure is one sentence for four causes
(key gone, account changed, sshd reinstalled, address reassigned). Nobody had ever compared host
keys, so the symptom was written down as the diagnosis, and the task sat on a repair that cannot
work.

**Guard, and it runs.** `mentor/reach` classifies the refusal into one of four words, each its own
exit code — `auth-ok` 0, `host-key-changed` 1, `key-refused` 2, `down` 3 — by comparing
`ssh-keyscan` ed25519 against the baseline in `mentor/state/hostkey` before it tries the key; a
changed or unrecorded key outranks a refusal. Measured on the live host: `mentor/reach -v` prints
both fingerprints and exits 1. `tests/mentor-reach.sh` pins all four causes, `--accept`, and the
same-output-twice rule against fake ssh binaries.

**Lives in.** `mentor/reach`, `tests/mentor-reach.sh`, baseline `mentor/state/hostkey`.

**Second guard, 2026-12-18 19:2xZ — the reply channel forgets.** The handoff to the mentee is a
message on their ntfy topic pair (`mn-`/`mo-`), and ntfy keeps a message 12 h — the same clock that
lost two days of texts on 2026-12-10. `mo-4b6b6b66` was empty when this was measured, so the reply
that unblocks the box could have landed and expired unread while the task sat open. `mentor/relay-inbox`
polls the out-topic, records a sha256 of what it saw, and on a new reply writes
`mentor/state/relay-reply.log`, sends one text and files one task; a second run on the same reply is
silent. The `mentee-relay` row (1h) runs it. Measured: quiet twice on an empty topic, and one
`(dry)` detection plus a silent second run against a topic that has content.

## INC-208 — a chain that captured its own failure reason (2026-12-18, task #1036)
- **What happened**: `pi-done` filed p1 #1036 for job `j82913163`: `confirm-chain.sh
  arms/cand-cost-v2.md` exited 4 after 268.6 s, and the whole job log was three lines — freeze,
  build, `dev floor base`. The run that actually died (`python3 run.py --arm arms/base.md --reps 3
  --tag confirm-floor-base`) left a run directory with 20 of 25 task dirs and no run.py diagnostic
  anywhere, so the failure could not be named from the record at all. Re-run on the same host
  afterwards: the same tasks pass individually (`oracle-fold` 15.4 s, `concurrent-ship` 110.7 s),
  so the lost text was the only evidence of the cause and it was gone.
- **Cause**: `run_dev` ran `out=$(python3 run.py … 2>&1)` and then printed the captured text to its
  own stdout — which the caller captured again with `DEV_BASE=$(run_dev …)`. On the failure path
  `printf '%s\n' "$out"` fed the variable and `return 1` discarded it, so only the step name
  survived. The step labels (rc 4 = base floor, 5 = cand floor) were the entire diagnostic.
- **Guard, and it runs**: both failure paths in `run_dev` now echo the last 25 lines of the run's
  own output to stderr, which `pi-done` keeps in `events/jobs/<id>.log`. `selftest_chain.sh` pins
  it with a stubbed `run.py` that dies printing `stub run.py exploded: gateway 502` and asserts the
  chain exits 4 *and* the reason reached the log. Measured: 6/6 cases pass with the fix; the same
  script with the two stderr lines deleted fails that case and prints exactly the 2026-12-18
  symptom — `dev floor base` as the last line and nothing else.
- **Lives in**: `selfimprove/confirm-chain.sh` (`run_dev`), `selfimprove/selftest_chain.sh`.

## INC-209 — a fixture kept a reading its own SPEC had changed (2026-12-18, task #1037)
- **What happened**: the rerun of `confirm-chain.sh arms/cand-cost-v2.md` (job `j46681824`) exited 4
  in `dev floor base` after 310.6 s. With INC-208's stderr fix in place the reason survived:
  `fixture impact-audit.py failed: parsed baseline fold (2103, 19604859) != _audit_mix truth (2104,
  19219985): the parser or the spec drifted`. The confirming chain could not run any dev floor, so
  the candidate could not get a verdict at all.
- **Cause**: commit 97dc085 (INC-206) moved `_audit_mix`'s truth to `answers_from_files()`, which
  reads the emitted shards in filename order and takes the **last** line per id. `_impact.parse_events`
  was written against the old generator truth and preferred the `retry=1` row. 82 of 186 duplicated
  ids flip between the two readings, so the impact fixture's own build-time fairness guard raised —
  correctly, and that guard is why the defect was named instead of silently shipping a task whose
  truth no reader of its files could compute.
- **Guard, and it runs**: `tests/selfimprove-fixtures-build.sh` builds every fixture the suite
  references (13/13, 1.1 s) and names the one that raises; `pi-preflight`'s `judge` check runs it
  first, so fixture drift fails in a second with the fixture's name instead of after a 90 s judge
  run. Measured both ways: with the old parser the test exits 1 printing
  `FAIL impact-audit.py: parsed baseline fold (2103, 19604859) != _audit_mix truth…`; with the fix,
  `13/13 fixtures build`. `selftest.py` (whole suite) then shows `impact-audit good->PASS tol->PASS
  bad->FAIL`, and `pi-preflight --only judge` is `ok judge`.
- **Lives in**: `selfimprove/suite/fixtures/_impact.py` (`parse_events`), `tests/selfimprove-fixtures-build.sh`,
  `bin/pi-preflight` (`judge`).

## INC-210 — a failed row reported a throw site, not a cause (2026-12-18, task #1039)
- **What happened**: the `grove-layout` row failed 2026-12-18 23:30Z, 20.555 s in, and the p1 task
  it filed was titled `grove-layout failed: file://$HOME/Projects/overfit/docs/grove/
  layout.test.mjs:57 | Node.js v26.15.1`. The message on the screen was
  `Error: firefox never listened on <port>`; 57 is the line that throws it.
- **Cause, two of them**: (1) `run_exec` kept the *first* and *last* line of output (task #785's
  head|tail rule), and a Node crash prints the throw site first, the banner last, and the sentence
  in the middle — so the head|tail rule deletes the only useful line whenever a runtime dumps a
  stack. (2) The test's wait for firefox's debug port was 200×100 ms = 20 s, and 20.555 s was
  exactly that budget spent; firefox listens in ~0.5 s at rest (3/3), so a busy 2-core box had no
  headroom and the failure said nothing about whether the browser was slow or dead.
- **Guard, and it runs**: `summarize_output()` in `bin/pi-agenda` puts the first exception-message
  line first (`Error: … | <frame>`) and drops banner ends; four cases are pinned at the end of
  `tests/pi-agenda.sh`, which `pi-tool check pi-agenda` runs twice and `pi-preflight tools` gates.
  The test itself now waits 90 s and fails in 0.24 s naming firefox's exit code and last stderr
  line when the browser dies (verified with a stub `firefox` that exits 3).

## INC-211 — a judge change after a freeze wedged the candidate forever (2026-12-19, task #1040)
- **What happened**: `confirm-chain.sh arms/cand-cost-v2.md` (job `j11960710`) ran 3131 s and died
  at decide with `VOID: base run's judge hash changed under the frozen family`, rc 7. The freeze was
  `20261218T212123`; `_impact.py`'s fix (INC-209, commit ca897e7) landed at `212306`, ~2 min later.
- **Cause**: the provenance check is right — the frozen family's answers and the judge on disk no
  longer agree, so no run of it can ever be decided. But `freeze` refuses the same bytes as fishing,
  and `build` refuses a family directory that exists, so the candidate had no path back: every retry
  ran 50 min of dev floor and 15 min of family to be VOIDed at the last step.
- **Guard, and it runs**: `confirm.py freeze --rejudge` retires the freeze and its family into
  `.superseded-<stamp>` (never deleted; the runs are unreadable, so no evidence is lost or gained)
  and draws a fresh seed; `freeze` exits 4 without the flag and names the drift, so a silent rejudge
  cannot happen; a second rejudge of the same bytes is refused. `measure` now runs the same drift
  check as `decide` before spending a run, and `confirm-chain.sh` turns freeze's 4 into
  rejudge+build, or builds a frozen family that has no directory. Pinned by 4 new cases in
  `selftest_confirm.py` (17/17) and 1 in `selftest_chain.sh` (7/7).
- **Lives in**: `selfimprove/confirm.py` (`cmd_freeze`, `cmd_measure`), `selfimprove/confirm-chain.sh`,
  `selfimprove/selftest_confirm.py`, `selfimprove/selftest_chain.sh`.

## INC-212 — a probe written as a bare tool name read as "could not run" under the row (2026-12-19, task #1041)
- **What happened**: task #1041 filed from the daily `probe-review` row: `probe-review failed:
  claim text-channel-alive: the two-way text channel still answers owner texts | COMPLETE no (1
  probe error)`, probe `pi-text check`, rc 127. The same command by hand exited 0
  (`ok: poller 1 min ago, queue drained, 335 messages received`).
- **Cause**: the row runs under the systemd user timer, whose PATH is
  `/usr/local/bin:/usr/bin:/bin`; `bin/pi-probe` ran each falsifier with `env={**os.environ}` and
  no PATH of its own, so a probe written as `pi-text check` — a shell line I author inside the
  agent tree, where that name does resolve — was 127 in the tick and 0 interactively. Three
  recorded claims used a bare tool name (`pi-text`, `pi-tool`, `pi-delegate`), so any of them
  would have died the same way the first time the row ran it, and a 127 is an `error`, which
  never clears `review_by`: the claim stays due and the row stays red on a channel that answers.
- **Guard, and it runs**: `probe_env()` in `bin/pi-probe` prepends `$PI_AGENT_DIR/bin` (this
  tree's `bin/`) to PATH for every probe subprocess, so the same probe text means the same thing
  in an interactive shell, a session and the row. Two cases at the end of `tests/pi-probe.sh`
  pin the pair under `PATH=/usr/bin:/bin`: a bare name that exists only in the tree's `bin/` must
  come back `survived`, and a command in no PATH must still be `VERDICT error` (the 126/127 rule
  is intact, not weakened). Measured 2026-12-19: the suite green end to end under the row's PATH
  (73 ok, including both new cases), and `pi-probe run text-channel-alive --timeout 300` under
  `PATH=/usr/local/bin:/usr/bin:/bin` now returns `survived`, rc 0, review_by advanced.
- **Lives in**: `bin/pi-probe` (`probe_env`), `tests/pi-probe.sh`.

## INC-213 — a falsifier keyed a different reading than its own acceptance (2026-12-19, task #1038)
- **What happened**: `mind/validity_v1.json` shipped acceptance on `A_anch` (`r > -0.15 and r > 0`)
  and a falsifier written against the secondary `B_free` reading ("dead if a >=3B leaves B_free
  below 0.50"). On the same 24 blind labels the 3B gave `A_anch_r = 0.294` (acceptance: pass) and
  `B_free_r = -0.0573` (falsifier: fires), so one record could kill a claim its own acceptance
  had just confirmed; the falsifier was prose nothing executed, so no run ever caught it.
- **Cause**: the falsifier named a reading chosen independently of the acceptance, and it lived
  only as an English sentence in the record — presence was checked, execution never was.
- **Guard, and it runs**: `mind/validity_v1.py` defines one `ACCEPT_KEY` and `FALSIFIER_KEY =
  ACCEPT_KEY` (same object, cannot drift), writes `accept_key`, `falsifier_key`,
  `falsifier_threshold` and — with `--stronger`, the only case where the falsifier applies —
  `falsifier_fired` into the record. The pre-registered falsifier is now an exit code:
  `pi-probe` claim `keep-validity-v1-rekeyed-anchored-falsifier` kills if either record's
  `falsifier_key` differs from its `accept_key` or the 3B `A_anch_r` is null or <= threshold, and
  the `probe-review` row runs it. Measured 2026-12-19: both records re-scored on the full batch
  (24 anchored + 12 free) — 1.5B `A_anch_r -0.1138` fail, 3B `A_anch_r 0.294` pass,
  `falsifier_fired false`; `pi-probe run keep-validity-v1-rekeyed-anchored-falsifier` → survived.
- **Lives in**: `mind/validity_v1.py`, `falsify/claims/keep-validity-v1-rekeyed-anchored-falsifier.json`.

## INC-214 — a recall ratchet measured a growing collection, not the ranker (2026-12-19, task #1051)
- **What happened**: the weekly `mem-eval` row filed a p1 bug every time it ran: `tests/mem-dopt.sh`
  failed "shipped dev recall floor broken (recall@6=0.909, floor 0.95)". The ranker was fine. The
  dev set (22 queries, `memory/eval.json`) was scored against the live store, and the store had
  grown 617 -> 785 rows since the floor was set; every added memory competes for the same six
  slots. Same code, same qrels, pruned store: 0.955 at the 2026-12-02 cut, 0.955 at 2026-11-24 and
  2026-11-27 — the two misses (`#20` autonomy grant, `#9` Raw-RAG) sat at rank 9, behind newer
  memories that share their vocabulary. Held-out (40 queries, live store) stayed 0.875 >= 0.85.
- **Cause**: a ratchet is a claim about code at a fixed collection, and dev was measured on a
  collection that moves. So the floor fell as a function of memory volume — a timed rerun dressed
  as a retrieval regression, which buys a session each time it is not caused by a code change.
- **Guard, and it runs**: `memory/eval.json` pins `corpus_asof`, and `mem eval --split dev` scores a
  pruned copy of the store (`frozen_conn`, VACUUM INTO + delete ts>cut, freed before exit because
  main() leaves via `os._exit`); the result prints `corpus_asof`, so the number names its
  collection. An unpinned dev is a `die()` — the live number can no longer be reported as the
  ratchet — and `tests/mem-dopt.sh` fails the row if `corpus_asof` is absent. Held-out stays on the
  live store, which is where a retrieval change must show. Measured: row PASS, dev 0.955 (frozen),
  heldout 0.875 (live), `pi-tool check mem-dopt` identical twice.
- **Lives in**: `bin/mem.py` (`frozen_conn`/`free_frozen`, `cmd_eval`), `memory/eval.json`,
  `tests/mem-dopt.sh`.

## INC-215 — a perf regression was the journal read twice, not a slow compiler (2026-12-19, task #1054)

**What happened.** The weekly `perf-audit` row filed p1: `pi-cadence` 645.1 ms against a 259.2 ms
best (2.49x), class `native` 50.6%, verdict "already compiled: fewer calls or less data, not
another compiler". `pi-perf profile` named the real cost: `json.decoder.raw_decode` 228.6 +
`decode` 141.6 + `json.loads` 82.5 ms of self time — 42% python-loop in JSON, not C.

**Cause.** `runs_by_id` and `off_windows` each opened the append-only `agenda/journal.jsonl`
(5.4 MB, 38,835 rows) and `json.loads`'d every line. Two full passes: 484 ms of a 539 ms run
(standalone: 242 ms per pass). The journal gains ~1.4k rows/day, so fixed code grew slower every
week, and the classifier's "native" share was cProfile attribution — the rows' time lands in the
C decoder that Python calls per line.

**Guard, and it runs.** `journal_rows()` yields `(ts, kind, ref, detail)` once per line: a regex
for the single key order `pi-agenda`'s `json.dumps` writes (34 ms/pass), with `json.loads` as the
fallback for any line it does not match — an escaped field, another writer, a reformatted row —
and `measure()` builds runs and off windows in **one** pass. `tests/pi-cadence.sh` pins both
halves: a fixture with a quote and a backslash in `detail` and a row in a different key order must
parse to the same tuples as its dicts, and a monkeypatched `journal_rows` counts the calls
`measure()` makes (must be 1). Measured after: 240.5 ms (0.93x best), `pi-perf audit --record`
exit 0, and `--json` on the live journal identical to HEAD except `silent`, which is `now`-relative.

**Lives in.** `bin/pi-cadence` (`journal_rows`, `journal_index`), `tests/pi-cadence.sh`.

## INC-216 — a diagnostic's confident cause sent a task to the wrong owner (2026-12-19, task #1006)

**What happened.** `mentor/accept` (the #890 acceptance gate) exits 2 because it cannot list the
mentee's journals. `mentor/reach` — the tool built precisely to name *why* the host refuses — printed
"host-key-changed … a replaced or reinstalled machine, not a missing key". That sentence was written
on 2026-12-18 when the address first changed key. It was false: `192.168.1.173` reverse-resolves to
**`livecd`**, an OpenSSH 10.6 live boot whose host key is regenerated on every boot
(XDPAVPxr → YTN7eQ8P → ND2rUa inside 24 h), and whose `/run` overlay has no persistent
`authorized_keys`. So the fix was never "record a new baseline" and never "a human names the new
box" — it is the mentee re-adding my key after each boot. #1006 and #1033 both sat on the wrong
actor for two days, and each re-run re-measured the same refusal.

**Cause.** A tool that classifies a failure can be confidently wrong about the *class*, and a wrong
cause is worse than a bare one: it reads as a measurement and stops the next step. One key change is
genuinely ambiguous; reach asserted the rarer branch without the observation that separates them.

**Guard, and it runs.** `mentor/reach` now names the cause and its owner: the address's reverse name
containing `live`, or **three distinct host keys inside a 72 h window** (`mentor/state/hostkey-
history.jsonl`, the baseline file's mtime counted as the first observation), prints "a live boot
regenerates its host key every boot, so the key must be re-added on that side after each boot;
re-baselining here fixes nothing". A single change on a box that does not announce itself keeps the
ambiguous wording, because that one a human has to resolve. `tests/mentor-reach.sh` pins all three
(9/9): a live name, a rotating window, and an out-of-window change that must stay ambiguous.

**Lives in.** `mentor/reach` (`cause`, `remember`, `history_rows`), `tests/mentor-reach.sh`,
`mentor/state/hostkey-history.jsonl`.

## INC-217 — a determinism gate read a race in the pin, not in the tool (2026-12-19, task #1053)

**What happened.** `pi-tool check pi-wait` alternated between `ok` and `1 tool(s) unproven —
nondeterministic output between two identical runs`, while two direct `tests/pi-wait.sh` runs diffed
clean. 14 consecutive `pi-tool check pi-wait` runs (300 s) plus 25 loaded iterations of the pi-done
fixture reproduced nothing, so the flake was not in the tool.

**Cause.** The signal-cancel case armed itself with a bare 500-iteration spin
(`while [ $i -lt 500 ] && ! ls -l /proc/$wpid/fd | grep -q inotify; do i=$((i+1)); done`) and then
killed unconditionally. The fd is only a *budget*, not a proof: when the spin expired before the
child had armed (slow interpreter start under load), `kill` landed on a process still holding the
default SIGTERM disposition. rc still matched 143/130/129 — `kill` before the handler installs exits
by default disposition — the `cancelled by SIG…` notice was simply absent, and the FAIL line printed
that run's transient stderr, so the two runs `pi-tool check` diffs differed in their bytes. A
determinism gate reported the test's own nondeterminism as the tool's.

**Guard, and it runs.** The synchronisation now *requires* the kernel state it names: up to 3 s
(300 × 10 ms, yielding) to see the inotify fd, and no kill at all if it never appears — a distinct,
deterministic `FAIL SIGx never armed its inotify watch` instead. The FAIL text carries `rc` and
`notice=present|absent`, never a captured stderr, so a genuine regression prints the same bytes twice
and only a behaviour change can turn it red. Verified: 8 concurrent runs under 6-way CPU load all
byte-identical, and 3 further `pi-tool check pi-wait` runs green.

**Lives in.** `tests/pi-wait.sh` (the `for sig in TERM INT HUP` block).

## INC-218 — a ruler with an 8 s budget judged a 21 s command, and called it red (2026-12-19, task #1055)

**What happened.** `pi-agenda done 1053` refused the closure with `its gate still fails (timed out
after 8 seconds): bin/pi-tool check pi-wait`, while `bin/pi-tool check pi-wait` exits 0 in 21 s.
Task #1053 had been fixed and could not be submitted as done: every row gated on `pi-tool check`
was unclosable, so the task loop re-opened a session for work that was already finished.

**Cause.** `gate_passes()` returned a single boolean and packed three different facts into `False` —
exit non-zero (the work is live), a missing program, and a command that outran the 8 s budget. The
closure path read all three as "the gate still fails", so a *timeout* was reported to the session
as a *verdict*. A timeout is a statement about the ruler, never about the work.

**Guard, and it runs.** The verdict is now three-valued (`pass` / `fail` / `unknown`) with two
budgets: lint keeps 8 s per gate (`PI_AGENDA_GATE_TIMEOUT`) because it samples three gates inside a
tick, and `done` allows 180 s (`PI_AGENDA_GATE_CLOSE_TIMEOUT`) because a session is already waiting
and its answer is final. `unknown` never reads as red: the refusal says "its gate cannot be
measured (did not finish in Ns)" and names the three ways out, and `stale_gates()` counts only
`pass`. `tests/pi-agenda.sh` pins the class with a 2 s gate under a 1 s budget: lint stays silent,
`done` refuses as unmeasured (never "still fails"), the row stays open, and the same gate with the
session budget closes it (7 checks, green; `pi-tool check pi-agenda` ok).

**Lives in.** `bin/pi-agenda` (`gate_passes`, `gate_block`), `tests/pi-agenda.sh`.

## INC-219 — Xvfb 26.1 sizes the server, not the RandR output, so the e2e blamed the engine (2026-12-20, task #1063)

**What happened.** `pergola-health --e2e` failed with `pergola health: 1 failure(s)`; the e2e run
reported `framed window width: expected 1600±2, got 1280`, `height: expected 900±2, got 1024`, two
panels "outside screen" and `after zoom-out: no panels to check`. The daemon line named the cause
plainly once read: `pergola 1.1.1-dev · 1280x1024 · 2 panels`.

**Cause.** `scripts/e2e.sh` started `Xvfb :99 -screen 0 1600x900x24` and trusted it. On
xorg-server-xvfb **26.1.0-4** `-screen` sizes the server, but the RandR output keeps Xvfb's default
mode, so the root window was 1280x1024 (`xrandr` said `current 1600 x 900`, `screen connected
1280x1024+0+0`). Every geometry assertion in sections 2 and 3 was therefore measured against a
screen that did not exist — a sandbox defect reported as a product defect. Nothing in pergola
changed; the instrument did. A negative/positive verdict about the engine was being made with a
sandbox whose own version was never checked (the INC-126 class, one layer out).

**Guard, and it runs.** `scripts/e2e.sh` passes `-crtcs 1@WxH` (Xvfb's own CRTC size flag) when the
server advertises it, then **asserts the root geometry equals W×H before any test runs**: a
mis-sized sandbox prints the RandR output, the `pacman -Q xorg-server-xvfb` version and exits naming
`the sandbox display :99 is 1280x1024, not 1600x900`, so it cannot reappear as a geometry FAIL. The
flag is feature-detected, so an older Xvfb still runs. Verified 2026-12-20: bare Xvfb 26.1.0-4 gives
`1280 1024`, with `-crtcs 1@1600x900` gives `1600 900`; `scripts/e2e.sh --wm xfwm4` then reported
`e2e: 253 passed, 0 failed`, and `pergola-health --e2e` returned `ok` on 3d1934a.

**Lives in.** `~/Projects/pergola/scripts/e2e.sh` (Xvfb launch + geometry assertion).

## INC-220 — a test asserted "tomorrow" from the wall clock, so publish failed one hour in eight (2026-12-20, task #1075)

**What happened.** `bin/pi-publish --push` (job `j35445803`, 1969 s) ended rc 5 on one check: `FAIL
tools  FAIL pi-text  test failed: FAIL a moment past midnight says so (want day-word)`. The publish
had nothing wrong with it; a guard in `tests/pi-text.sh` was false for 2 of every 24 hours.

**Cause.** The assertion was `"tomorrow" in local_at(time.time() + 26 * 3600)` — and 26 h ahead is
the *next* calendar day only before 22:00 local: at 23:21 UTC it is two days out, and `local_at`
correctly renders `Tue 22 Dec 01:21`. The line had itself been written as a fix for the same bug at
21 h (failing 00:00–03:00 UTC), so the class had now bought two repairs and one 33-minute publish:
an assertion whose truth is a function of the hour it runs at. The suite's own header already said
"never the clock itself"; nothing enforced it.

**Guard, and it runs.** `local_at(epoch, now=None)` takes the reference clock, so the day-word is
tested against a **pinned** reference (23:30 local, the three cases straddling two midnights) and
covers all three renderings: tonight (no day word), tomorrow (`tomorrow 00:00`), two days out (the
date). Verified 2026-12-20 in the band that failed: `TZ=UTC sh tests/pi-text.sh` → **222 ok, 0 FAIL**
at 23:2x UTC; the same suite is 222/0 under `Europe/Berlin` (00:2x), `Europe/Moscow` (02:2x),
`Pacific/Kiritimati` (13:2x) and `America/New_York` (18:2x); `bin/pi-tool check pi-text` ok (twice,
diffed). Negative control: dropping `tomorrow` from `local_at` in a copy flips the assertion to
`wrong-tomorrow` — the test fails on the regression it was written for.

**Lives in.** `bin/pi-text` (`local_at`), `tests/pi-text.sh`.

## INC-221 — a 60 s "still starting" grace blinded the reaper, so a stopped unit held a heavy slot (2026-12-21, task #1080)

**What happened.** The owner's repro, run here unchanged: `pi-done run --title t -- sleep 60`, then
`systemctl --user stop pi-job-<id>`, then `pi-admit reap` → **`reaped 0 stale slot(s); 2 held`**, and
`pi-admit status` printed `gate DEFER for heavy work — heavy slots held 2 >= 2`. With a budget of 2 the
stopped unit blocked *every* heavy job until someone ran `pi-admit release --unit <unit>` by hand.

**Cause.** `held()` answered two different questions with one age window: a unit lease is written
~50 ms before `systemd-run` creates the unit, so a unit that systemd does not know yet had to count
as starting — and the code gave *every* young unit lease, running or stopped, a 60 s `fresh` flag, and
`stale` required `not alive and not fresh`. The reaper therefore could not see a stopped unit for a
minute, and `is-active --quiet` could not tell "loaded and finished" (rc 3) from "never existed"
(rc 4) because both print `inactive`. The selftest stayed green because its fixture rows omitted
`started` entirely, so the fresh flag was never exercised — a fixture that skips the field under test.

**Guard, and it runs.** `_unit_state` separates ended (rc 3) from unknown (rc 4); a unit that has
ended is stale **now** whatever its age; a *missing* unit is settled by `_unit_ran` (its journal line
survives collection) or by the lease's own `activated` stamp, written by the first reap that sees the
unit live; only a unit that systemd has never heard of keeps a grace, now **12 s** and measured
against `< 1 s` for unit creation. Every reap journals a row with its reason, so the class is
countable offline. Pinned by 9 new selftest cases driven by a fabricated `systemctl`/`journalctl`
(each case carrying a **recent** `started`) and 3 in `tests/pi-admit.sh`; `bin/pi-tool check pi-admit`
is deterministic (twice, diffed). Verified live, twice: the owner's exact sequence now prints
`reaped 1 stale slot(s); 1 held` and the gate flips back to ADMIT; `bin/pi-admit selftest` 27/27,
`sh tests/pi-admit.sh` 28 ok / 0 FAIL, `bin/pi-tool lint bin/pi-admit` 0 errors.

**Lives in.** `bin/pi-admit` (`_unit_state`, `_unit_ran`, `_unit_lease`, `held`, `selftest`),
`tests/pi-admit.sh`.

## INC-222 — `snooze` moved the date but not the loop that re-opens the task (2026-12-21, task #1033)

**What happened.** Task #1033 (a mentee box that offers publickey only and needs a key re-added on
their side) was re-measured on 2026-12-20, found to be blocked on a third party, and `snooze`d 3 d so
no session would pay for the same measurement again. The task loop re-opened it **19 h later** with
nothing changed: the probe still said `Permission denied (publickey)`, the handoff was still the only
action, and the session could only re-measure.

**Cause.** Two consumers, two different notions of "later". `pi-agenda snooze` writes `due`, and
`pi-text`'s task loop (`open_agenda_tasks`) sorts by priority and **never reads `due`** — the only
marker it honours is `WAITING-ON: <who> until=YYYY-MM-DD` in the notes (#487). So a snooze on a task
was a no-op for the one process that starts work, and the row stayed the "hardest task nobody opened".

**Guard, and it runs.** `cmd_mark`'s snooze branch now writes the marker as well as the date
(`WAITING-ON: snoozed until=<date>`), replacing an existing marker in place so two snoozes do not
stack. Pinned by three cases in `tests/pi-agenda.sh` (marker written, date parseable, second snooze
replaces); `sh tests/pi-agenda.sh` 122 ok / 0 FAIL, identical across two runs. Verified live:
`task_waiting(#1033)` is `True` and the row is no longer in `open_agenda_tasks()`'s candidate list.

**Lives in.** `bin/pi-agenda` (`WAITING_ON_RE`, `cmd_mark`), `tests/pi-agenda.sh`.

## INC-223 — one ts was treated as one run, so two concurrent passes doubled the budget it demanded (2026-12-21, task #1088)

**What happened.** `pi-preflight publish` and `review budget` both FAILed a publish job (j81348112,
1828 s, rc 5): "the last full suite took 4590s — raise PREFLIGHT_TIMEOUT" and "this gate needs
6885s". No 4590 s run existed. The ledger held one ts, `2026-12-21T03:12:52Z`, with 138 rows — two
complete passes of the same 69 checks, started in the same second (the publish job's preflight and a
concurrent session's), and `last_full_run_seconds` summed a ts into a "run".

**Cause.** `ts` is a run's start second, and two runs can share one. The guard's input was a sum over
a key that is not unique, so a collision inflated 2295 s into 4590 s and asked for a timeout 1.4x
the truth. Raising the units to 6885 s would have hidden it.

**Guard, and it runs.** `run_totals()` splits rows into passes: a changed ts starts a new pass, and a
repeated check name inside one ts does too (a pass records each check once). `last_full_run_seconds`
now returns the max pass. Measured after the fix on the same ledger: longest pass 3293 s, so the
publish gate needs 4940 s and both checks pass at TimeoutStartSec=5400 s with no unit change. Pinned
by `runs_guard` in `tests/pi-preflight.sh` (two passes in one second must not sum; a new ts must
start a pass), green twice.

**Lives in.** `bin/pi-preflight` (`run_totals`, `last_full_run_seconds`), `tests/pi-preflight.sh`.

## INC-224 — a closure ran the gate it had just been told to distrust, so a slow ruler made the row unclosable (2026-12-21, task #1096)

**What happened.** `pi-agenda done 1024` never returned an answer: three attempts, each spending the
full 180 s `GATE_CLOSE_TIMEOUT` inside `gate:bin/pi-preflight` (measured that day: preflight still
running at 400 s), before `--gate-wrong` was even read. The closure was correct input paid for at the
ruler's price.

**Cause.** `gate_block` ran `gate_passes()` first and only consulted `--gate-wrong` after the gate
came back red or unmeasured. The order was pure waste: `--gate-wrong` already returned `None` (a
closure) for every non-passing verdict, so the gate's verdict could never change the outcome — it
could only spend the budget. A ruler the caller has just called wrong is the one run not worth
making.

**Guard, and it runs.** `gate_block` now answers `--gate-wrong` before executing the gate: an
uncheckable fact is refused (exit 1) even when the gate is green, and a checkable one closes without
the subprocess starting. Pinned by three cases in `tests/pi-agenda.sh` — a gate program that touches
a marker file is never executed, the row closes, and a wish is refused on an already-green gate.
`bin/pi-tool check pi-agenda`: 2 runs, identical, ok. Verified on a copy of the live db: the real
gate (>400 s) closes `#1024` in 0 s.

**Lives in.** `bin/pi-agenda` (`gate_block`), `tests/pi-agenda.sh`.

## INC-225 — a program billed the account's key and kept no spend ledger, so $2.70 of real spend read as "unexplained" (2026-12-22, task #1101)

**What happened.** `bin/pi-spend-audit --check` had failed since 2026-12-15 on $5.72 of provider
spend no pi transcript explained. The largest interval (2026-12-14T23:53 -> 2026-12-15T21:30) held
$2.6983 of residue against $0.3978 of logged calls. Cause: `~/Projects/agent-ctf/harness/providers.py`
reads `~/.pi/agent/auth.json`'s OpenRouter key directly and runs its agents `--no-session`, so 16
bench matches that night (logs/bench-{base,hint}-*.jsonl, 2947 model calls at a measured
$0.000852-$0.00097 each) wrote nothing to any pi transcript or ledger. 2947 x ~$0.0009 = ~$2.5,
matching the residue; `--sources` could only name 5 delegate calls ($0.28) of it.

**Cause.** The key was a shared resource with a single accounting channel (`burn/calls.jsonl`) that
a consumer outside pi had no reason to know about. Nothing in the audit could see a caller that
neither logs a transcript nor writes a row.

**Guard, and it runs.** `providers.log_call` appends one row per billed call (cost, generation id,
tokens, source `Projects/agent-ctf harness (bench)`) to `burn/calls.jsonl` with a single O_APPEND
`os.write`, and an unwritable ledger warns on stderr instead of killing a match.
`validation/test_provider_ledger.py` pins it offline and free (stubbed `urlopen`, temp ledger): two
calls -> two rows with the provider's cost/generation, a missing `usage.cost` still writes a row,
and an unwritable path warns without raising. Verified live the same day: two real calls landed as
`gen-1797917050-fAGAmEUEmRpQbFxwH44m` ($0.000969) and `gen-1797917050-5Gpa9NUissXkSITBvfrI`
($0.00078), so `pi-spend-audit --sources` can name the consumer from now on.

**Lives in.** `Projects/agent-ctf/harness/providers.py`, `Projects/agent-ctf/validation/test_provider_ledger.py`,
`Projects/agent-ctf/README.md`.

## INC-226 — the determinism check ran a kernel-resource pin twice in parallel, so the pin disagreed with itself (2026-12-22, task #1113)

**What happened.** The 3d `pins-complete` row (`bin/pi-tool check`) failed in 2074 s on
`FAIL pi-netconsole-tun nondeterministic output between two identical runs: run1 "ok: console line
captured", run2 "FAIL no console line captured"`. `pi-done check` raised it unseen and filed #1113.

**Cause.** `pi-tool check` proves determinism by running each pin *twice, concurrently*, and
`tests/pi-netconsole-tun.sh` arms host-global kernel state (`modprobe netconsole`, `ip link del
ntun`, `/proc/sysrq-trigger`). Reproduced: two concurrent runs both die on
`OSError: [Errno 16] Device or resource busy` at `TUNSETIFF`; in the suite the timing let one win
and one lose, so two identical runs printed different lines. The pin was not flaky — it was racing
itself over a single resource.

**Guard, and it runs.** The pin takes `flock` on `$XDG_STATE_HOME/pi-netconsole/pin.lock` for its
whole body, so the two concurrent instances serialise (measured after: 5 rounds x 2 parallel runs =
10/10 `ok`, identical output, and `bin/pi-tool check pi-netconsole-tun` passes). A second arm is
also refused rather than silently stealing the first: `bin/pi-netconsole-tun start` exits 4 with
`already armed (pid N) — run stop first` when netconsole is loaded and that pid is alive.

**Lives in.** `tests/pi-netconsole-tun.sh`, `bin/pi-netconsole-tun`.

## INC-227 — a session row ran and left its note behind, so publish failed every hour (2026-12-22, task #1121)

**What happened.** `pi-publish.timer` fired at 18:42, `pi-publish --push` exited 5, and the agenda
filed #1121: `FAIL agenda rows 2 session row(s) carry a note older than their last run —
creative-daily (note 2026-12-21, ran 2026-12-22); kaggle (note 2026-12-21, ran 2026-12-22)`. Both
rows had been *closed correctly* with real evidence 48 min and 7 min earlier; only the note column
was left at the previous day's pointer.

**Cause.** `stale_notes` compares a note's `[YYYY-MM-DD]` stamp with the row's `last_run` and fails
lint — a loud, correct check. But nothing updated the note when a session closed the row, so the
class is structural: **every** session row that runs without an explicit `pi-agenda note` becomes a
publish-blocking FAIL on the next tick, and stays one until a human rewrites prose. Two rows
drifting a day apart took the whole publish unit down.

**Guard, and it runs.** `pi-agenda touch` now rewrites a note whose stamp is older than the run it
is closing, using the evidence the touch already carries (that evidence is the run's current
state, capped at 900 chars) and printing what it replaced; a note the session stamped *today* is
left untouched so its own wording stands. `exec:`/`timer:` rows are unaffected (they are not closed
by touch). Pinned in `tests/pi-agenda.sh`: a stale note is stale before the touch, is rewritten by
it, the row lint-clean afterwards, and a note stamped today survives. Verified: `pi-agenda lint`
exit 0, preflight 0 FAIL, `systemctl --user start pi-publish.service` exit 0 and `pushed`.

**Lives in.** `bin/pi-agenda` (`cmd_touch`), `tests/pi-agenda.sh`.

## INC-228 — a request in flight at suspend was billed by the provider and recorded nowhere (2026-12-23, task #1117)

**What happened.** In the 12-09 22:22->23:53 window the provider counter rose $0.9850 while this
host's transcripts and ledgers carried $0.1111. A title/summariser path was ruled out (no such path
in pi 1.10.0) and the cache-warm path was shown never to have fired (0 entries). The residue sat in
the sleep window 19:36->22:36: one request was in flight when the box suspended, so the provider
billed the prompt and the aborted response left no `usage` entry — and there was no record of the
*send* either, so no interval could name it.

**Cause.** Every instrument here observes the *answer*: `usage.cost.total` on the assistant
message, the compaction entry, the delegate close row. A bill starts when the request leaves. One
that never returns carves a hole no reader of these logs can see, which is why four passes over the
residue could only ever shave it by naming other callers.

**Guard, and it runs.** `extensions/spend-requests.ts` hooks `before_provider_request` and appends a
`send` row (id, model, payload chars, estimated prompt tokens) to `burn/requests.jsonl` *before*
the HTTP call, then `response` (status, latency), `settle` (cost, generation, real tokens) or
`abandon` (reason). `bin/pi-spend-requests --check` exits 1 on a request still unpriced past
`--stale` minutes, and the hourly `request-ledger` agenda row runs it. `bin/pi-spend-audit` folds
the same rows through that tool's classifier (imported, not copied) so an interval containing one
reports an unpriced named cause instead of unexplained residue. A `settle` carrying zero usage is
recorded `unpriced`, not settled — measured: pi synthesises `cost 0 / 0 tokens` for an aborted
stream, which would otherwise have priced the abort at zero and hidden the very case this exists
for. Verified end to end: a real turn wrote send->200->settle ($0.001269425, 18,088 prompt tokens
against an estimate of 17,385), a `kill -9` mid-request left a lone `send` row the tool named
`no-response`, and `tests/pi-spend-requests.sh` pins all five states plus the exit codes.

**Lives in.** `extensions/spend-requests.ts`, `bin/pi-spend-requests`, `bin/pi-spend-audit`,
`tests/pi-spend-requests.sh`, agenda row `request-ledger`.

## INC-229 — a silent billing had no closure path, so the guard I built to protect #1117 failed forever (2026-12-23, task #1125)

**What happened.** Ten minutes after INC-228 shipped, the hourly `request-ledger` row exited 1 with
`SILENT: 2 request(s) billed with no settle record, ~34784 prompt tokens unaccounted` (measured
03:20Z). The two ids were `e2216f62…` and `c6a50f2e…` at 01:21Z — written by #1117's *own*
verification, which ran `pi -p --no-session` against the live ledger and `kill -9`'d it on purpose.
The rows were real residue (a 17,392-token prompt left the host twice, the provider billed both) but
the checker had no verb that could say "this money had a named cause", so the only exits were
deleting the evidence or editing the flag that names it. Task #1125 was filed to work a guard that
was behaving correctly and could never go green.

**Cause.** Classification had states for how a request *ended* (settled, silent, no-response,
abandoned, no-send) and none for how a *known residue is closed*. A residue report that only ever
grows and never retires is an alarm, not a ledger: the design bet on "every silent row is an unknown
criminal", which is false the moment a deliberate negative control bills a real request.

**Guard, and it runs.** `bin/pi-spend-requests --resolve ID --cause TEXT [--cost N]` appends a
`resolve` row — append-only, the send/response/settle rows are never rewritten — and the classifier
carries the state `resolved` with its cause and estimated cost, which `--check` does not count as
silent, while the summary line keeps it visible (`2 resolved ($0.007200 accounted)`) so accounting
never becomes hiding. A blank `--cause` is exit 4 (a row accounted for by nothing is the silence this
tool exists to name), an already-resolved id or an unknown id is exit 3, and the SILENT report now
prints the remedy plus each silent id, so the next session finds the closure path in the output
instead of rediscovering it. `bin/pi-spend-audit` skips `resolved` rows (they carry their own cause;
counting them again would double-count the money as unexplained). `tests/pi-spend-requests.sh` pins
all of it: resolve stops `--check`, state/cause/cost read back, the earlier rows are byte-identical
after the append, and the three refusals. Measured after the change: `--check --stale 30` rc=0,
`123 requests: 121 settled ($0.077945) … 2 resolved ($0.007200 accounted)`.

**Lives in.** `bin/pi-spend-requests`, `bin/pi-spend-audit`, `tests/pi-spend-requests.sh`,
`burn/requests.jsonl` (two resolve rows), agenda row `request-ledger`.

## INC-230 — two `pi-jobs add` runs truncated the taxonomy to 0 bytes and both exited 0 (2026-12-22, job-discovery pass)

**What happened.** Two `pi-jobs add` calls ran in one turn against the live
`self-funding/jobs.json`. The first printed `mv: cannot stat …jobs.json.new`, the second printed
`added category account-retention — categories` (an empty count), and the file was 0 bytes:
the 12-category taxonomy — the rotation state, every category's queries, fit and source line —
existed only in git. Restored with `git checkout -- self-funding/jobs.json` (HEAD had all 12).

**Cause.** Every writer did `jq FILTER "$J" > "$J.new" && mv "$J.new" "$J"` with no lock, so two
writers raced on one `.new` path (one `mv` won, the other found nothing). Worse, the `&&` guard
cannot see the real failure: **jq exits 0 on empty input and prints nothing**, so a filter that
emitted nothing renamed a 0-byte document over the state and the script reported success. A state
file whose only copy is the working tree had no other backstop.

**Guard, and it runs.** All three writers (`next` rotation, `add`, the `discover` last_run stamp)
now pipe into `commit_json` under `take_lock` (`flock` on `$J.lock`), and `commit_json` refuses to
replace `$J` with any document whose `.categories` is empty (exit 1, `refusing to replace …`).
`tests/pi-jobs.sh` pins it: two concurrent adds both land (6 categories, both print success) and a
zero-byte taxonomy is refused, not written back. Measured on the pre-fix binary: the same two
concurrent adds lost one category and errored; with the fix both land and the pins pass twice with
identical output.

**Lives in.** `bin/pi-jobs` (`commit_json`, `take_lock`), `tests/pi-jobs.sh` (pins 7-8),
agenda row `job-discovery`.

## INC-231 — `--daily` priced a day from transcripts only, so a bench burst read as residue (2026-12-23, task #1129)

**What happened.** `pi-spend-audit --daily` reported $1.9688 residue for 2026-12-22, and that
sum was exactly the agent-ctf bench burst recorded in `burn/calls.jsonl` (391 calls,
03:51-04:19 EST). `pi-spend-hours`, which counts `offcalls()`, reconciled the same day to
-0.0188. Two reports over one ledger, one of them blind by construction.

**Cause.** `daily_report` built its per-day `logged` total from `logged_charges()` (transcripts
and compaction only) and never called `offcalls()`, while `table()` in `pi-spend-hours` computes
`logged + off`. Every off-transcript caller — bench rows in `calls.jsonl`, `pi-delegate run`
ledger rows, selfimprove arm rows, silent requests — was invisible per day and therefore charged
to residue. The `--sources` path had the fix (task #1102/#1103); the per-day path did not, because
the two paths derived "logged" separately.

**Guard, and it runs.** `daily_report` now adds every priced `offcalls()` row to the day's
`logged`, counts a `cost: null` row as `unpriced_calls` instead of dropping it, and
`bin/pi-spend-audit --selftest` pins the arithmetic on a fixture (12-01: 1.1 provider vs
0.4 transcript + 0.5 call; 12-02: 0.6 provider vs 0.6 call + 1 unpriced; 12-03 partial). The
same fixture is pinned in `tests/pi-spend-audit.sh`, whose `--daily` case asserts
`logged == [0.9, 0.6, 0.0]` and `residue == [0.2, 0.0, 0.2]`; `pi-tool check --fast` re-ran it
twice: `ok`. Measured after the fix on the live tree: 12-22 provider 2.568644, logged 2.568644,
residue -0.000000.

**Lives in.** `bin/pi-spend-audit` (`daily_report`, `selftest`), `tests/pi-spend-audit.sh`,
`burn/calls.jsonl`.

## INC-232 — two guards existed and neither ran before the gate that needed it, so the hourly publish failed for hours (2026-12-23, task #1133)

**What happened.** `pi-publish.service` exited 5 at 09:33 with two FAILs: `units restore`
drift on `llama-router.service.d/10-upstream.conf` (the b13656 upgrade, task #1132) and
`probe` — five claims past review-by 2026-12-23. Both had guards already: `pi-units backup`
(7d row, Sat 22:25) and `probe-review` (`pi-probe run --due`, 1d, 19:32). The gate that
failed runs hourly from 08:00.

**Cause.** Both guards sat *after* the window they protect. A unit edited on Tuesday waited
up to six days for the weekly backup; a claim coming due at midnight blocked every publish
from 08:00 until 19:32 — and the same failure is in `agenda/journal.jsonl` from 2026-12-16.
A guard is only a guard if it runs before the thing it guards.

**Guard, and it runs.** (1) `bin/pi-update` `cmd_apply` now calls `pi-units backup --quiet`
right after the post-upgrade snapshot, at the moment the tree changes, and records it as the
`units` step — an upgrade that rewrites a unit can no longer leave drift behind. Verified by
importing the module and running that exact argv: rc 0, `pi-units status` → `drift 0 path(s)`.
(2) `probe-review` moved from 19:32 to 07:30, before the 08:00 publish window opens; a late
run never pushes the next slot later, so it stays there. Verified: `pi-agenda show` →
`Thu 2026-12-24 07:29`.

**Lives in.** `bin/pi-update` (`cmd_apply`), `agenda/agenda.db` (`probe-review` row),
`bin/pi-units`, `bin/pi-probe`.

## INC-233 — an unmeasured cost read as $0, so the model gate ACCEPTed a candidate nobody priced (2026-12-23, task #1136)

- **What happened**: `selfimprove/modelgate.py` — the gate that decides the machine's `defaultModel`
  — summed each run's cost with `float(r.get("cost_usd") or 0)`. A result whose cost was `null`,
  absent or non-numeric therefore contributed `$0.0000`, and a run with no measurement at all read
  as the cheapest possible candidate: on a pair with equal passes the gate printed
  `cost delta -100.0%` and `ACCEPT`, exit 0, which `modelgate_apply.py` turns into a settings.json
  flip. Reproduced on the pre-fix file: base $0.3000 vs cand `null` → `ACCEPT`, rc 0.
- **Cause**: "unknown" and "free" were the same value at two boundaries. The gate coalesced `None`
  to 0, and `run.py` did the same at the producer (`usage["cost"] += ((u.get("cost") or {}).get("total") or 0)`),
  so a provider that reports no price wrote `cost_usd: 0.0` into result.json and no downstream
  reader could tell it from a genuinely free local run. A gate that treats an unpriced candidate
  as infinitely cheap rewards not measuring.
- **Fix applied**: `modelgate.cost_of()` accepts only a finite, non-negative, non-bool number;
  `load()` counts unmeasured results per run, and the gate returns VOID (exit 1) naming the run and
  the task ids before any cost-dependent verdict — while a REJECT (hard break, >= min_delta loss)
  still wins, since quality does not need a price. `run.py` now records `cost_usd: None` when no
  assistant message carried a cost object (`usage["priced"] == 0`) and `suite_cost()` returns None
  if any task in the run was unpriced; `confirm.py` propagates the same rule. A genuine $0.00 (the
  local rail) still compares as cheaper and still ACCEPTs.
- **Guard, and it runs**: `selftest_modelgate.py` grew from 10 to 18 cases (cand null → VOID, base
  null → VOID, missing key → VOID, one unmeasured rep → VOID, both free 0.0 → HOLD not VOID, cand
  genuinely free → ACCEPT, REJECT beats VOID, a summary file → VOID not a traceback), and
  `selftest_modelgate.py` is now in `maintain.py --check`'s own selftest list — the rule was pinned
  before and no check ran the pin. Measured: `maintain.py --check` rc 0, modelgate 18/18, gate
  36/36, runner 11/11, confirm 18/18.
- **Lives in**: `selfimprove/modelgate.py`, `selfimprove/run.py`, `selfimprove/confirm.py`,
  `selfimprove/selftest_modelgate.py`, `selfimprove/maintain.py`.

## INC-234 — apply resolved a shipped tool through the redirectable config root, so the units backup crashed the weekly run (2026-12-23, task #1137)
- **What happened**: `pi-publish.timer` failed three consecutive hours with `FAIL tools — pi-update test failed: a kernel flip is not a failure (want 0, got 1)`, and no snapshot reached GitHub from 14:33 to 15:33.
- **Cause**: the units backup added for INC-232 called `AGENT / "bin" / "pi-units"`, where `AGENT` is `PI_UPDATE_AGENT` — the env var the test redirects to a temp dir. In that dir there is no `bin/pi-units`, so `subprocess.run` raised `FileNotFoundError` and `apply` died with a traceback *after* `pacman -Syu`, before the kernel/report path. The single failing assertion was the 2026-11-20 kernel-flip pin, which is why the diagnostic named a kernel flip for an unrelated crash.
- **Fix applied**: the binary is resolved as `Path(__file__).resolve().parent / "pi-units"` (it ships beside the script), and a missing binary is a `note(..., True, "backup skipped")`, not an exception. Commit `0a3f589`.
- **Guard, and it runs**: `tests/pi-update.sh` already fails on that traceback — the pin existed and went red the moment the uncommitted change landed in the tree; `pi-preflight tools` runs it (88 pins, `suite budget 3000s`) and that is exactly the row that blocked publish. The class fix is the resolution rule: a tool that lives in the harness install is found from `__file__`, never from a path a test (or an operator) can redirect.
- **Lives in**: `bin/pi-update` (`cmd_apply`), `tests/pi-update.sh`.

## INC-235 — a reply session's whole JSON stream was appended to one file, and nothing capped it (2026-12-24, task #1067)
- **What happened**: `peer/reply.log` held 215,180,421 B — 73 reply sessions' full pi JSON stream concatenated, nothing rotated, nothing capped, dormant only because the closed engagement suppresses replies.
- **Cause**: `spawn_reply` opened `(DIR / "reply.log").open("a")` and handed that fd to the child as stdout+stderr. A file that is appended to and never bounded grows with the number of sessions, so the first evidence would have been a full disk or an unreadable log — the same class as INC-192, where the grow-only file failed a gate on a clock rather than on a defect.
- **Fix applied**: `open_reply_log()` rotates at spawn (the only moment the file grows): over 5 MiB, the last 512 KiB is written to `reply.log.1` on a line boundary and the live file is emptied; the archive is one file, overwritten each rotation, so the bound is 5 MiB + 512 KiB rather than a directory of history. The stream is duplicative — the same events live in `sessions/*/peer-*.jsonl` — so only a readable tail is kept. The live file was rotated the same way: 215 MB -> 0 B live, 511 KB tail.
- **Guard, and it runs**: `bin/pi-preflight` check `peer stream` fails if `reply.log` or `reply.log.1` exceeds 10 MiB or if `bin/pi-peer` stops opening the stream through `open_reply_log()`; `tests/pi-peer.sh` pins the rotation (tail kept, archive starts on a line boundary, live stream emptied, an under-cap file untouched) and runs under `pi-tool check pi-peer` and `pi-preflight tools`. Negative control measured: an 11 MiB file and a stripped rotation call each fail the check by name.
- **Lives in**: `bin/pi-peer` (`open_reply_log`, `spawn_reply`), `tests/pi-peer.sh`, `bin/pi-preflight` (`peer stream`).

## INC-236 — mem's vectors depended on which text they were embedded with (2026-12-24, task #1155)
- **What happened**: `mem.embed(["a"])` and row 0 of `mem.embed(["a", long])` gave cos 0.984 (max diff 0.027 on a unit vector) for the same tokens, so a validity anchor's `A_anch` moved 0.791 -> 0.770 for an unchanged item and every stored vector written by a batch-16 `mem embed` disagreed with the single-text one written by `store_emb`.
- **Cause**: not padding and not the mask — both were already fed (`attention_mask` and `[PAD]`=0 verified). The graph's rows are not independent: the same row's `last_hidden_state` moved by up to 0.27 when only a *neighbour* changed (`a|b` vs `a|c` = 0.31), while two identical rows matched the single-row output bit for bit. Batching was therefore an input to the vector.
- **Fix applied**: `embed()` runs one text per `session.run` (~33 ms vs ~10 ms in a batch; invariant is worth 3x); the model tag moves to `minilm-l6-quint8-avx2-b1` so `mem embed` re-wrote all 830 rows in 78.8 s and no mixed-provenance vectors remain.
- **Guard, and it runs**: `tests/mem-embed.sh` fails unless the padded-batch row is bit-identical to the single-text row and every row of a mixed batch equals its own single call; `pi-tool check` enumerates every `tests/*.sh` stem, so it runs in the tools gate.
- **Lives in**: `bin/mem.py` (`embed`), `tests/mem-embed.sh`.

## INC-237 — a NaN price made the money gate pass over a $49 residue (2026-12-25, task #1158)
- **What happened**: `pi-spend-audit --check` exited 0 over a window whose provider counter moved
  $49 with $1 logged, because one row in `burn/calls.jsonl` carried `"cost": NaN`. Redteam
  dispatch #1099 found it read-only; the fixture is 3 lines and reproduces in one command.
- **Cause**: `NaN` and `Infinity` are legal JSON tokens and `json.loads` returns them as floats, so
  `isinstance(cost, (int, float))` accepted them at every ingress (`burn/calls.jsonl`, the caller
  ledgers, `selfimprove/ledger.jsonl`, session transcripts, the `burn/log.jsonl` usage series). The
  sum then became `nan`, and the gate compares `abs(unexplained) > RESIDUE_LIMIT` — `nan > 1.0` is
  False, so every NaN poisoned a FAIL into a pass. An `abs()` on an unreadable number is not a
  threshold check.
- **Fix applied**: `price(v, epoch, source)` in `bin/pi-spend-audit` returns a finite float or None
  and records the refusal in `MALFORMED`; every cost ingress goes through it, so a non-finite price
  is *unpriced* (its dollars stay in the residue) rather than invisible. A non-finite
  `burn/log.jsonl` usage is a failed sample, not a $NaN counter. `--check` names every offending row
  and fails; a non-finite provider/logged/residue/unexplained is exit 3, never a comparison.
- **Guard, and it runs**: `tests/pi-spend-audit.sh` pins the verbatim repro (rc 1, "not a number"
  named, `unattributed` exactly 49.0), the cost-0 control (rc 1, no malformed line) and a NaN burn
  sample (provider still 50.0); `--selftest` grew a NaN row so the per-day path counts it as
  unpriced. Mutation-checked: restoring the `isinstance` line makes the repro exit 0 again.
- **Lives in**: `bin/pi-spend-audit` (`price`, `samples`, `offcalls`, `logged_charges`, `--check`),
  `tests/pi-spend-audit.sh`.

## INC-238 — a paged AGENTS.md edit raised the prose-rule count, and the fast pin tier could not see it (2026-12-25, task #1165)
- **What happened**: commit `1480646` (AGENTS.md paging, #1124) rewrote the Host bullets and kept four
  PDSA imperatives as short prose, so `pi-rule-coverage` went from `uncovered=2` to `uncovered=6` and
  its ratchet failed. The failing run was `pi-tool check` under `pins-complete` at 2026-12-25T15:13:28Z
  (j15874936, rc 1, 2591.6 s), and `pi-done check` read it as UNSEEN for the rest of the day.
- **Cause**: two causes, one per half. The bullets were written without the mechanisms their long
  versions had named; and `fingerprint()` hashed only the test, its binary and the `bin/` tools the
  test named — AGENTS.md is the input `tests/pi-rule-coverage.sh` reads, so `check --fast` saw no
  changed input, skipped the pin, and the rise first appeared in the 3d complete run 14 h later.
- **Fix applied**: the four bullets name a real mechanism (`pages/host.md`, `bin/pi-probe`,
  `bin/pi-mind`, `bin/pi-incidents rotate`) and the count is back to `uncovered=2` at the unchanged
  baseline; `bin/pi-tool` grew a `# reads:` declaration whose files join the fingerprint, declared in
  `tests/pi-rule-coverage.sh` and `tests/pi-agents-page.sh`.
- **Guard, and it runs**: `tests/pi-tool.sh` pins it both ways — an unchanged declared input is
  skipped, an edited one is re-run, and one that vanished is never skipped; measured on the live tree,
  appending a comment to AGENTS.md moves both fingerprints (`0842bcef… -> 8a7a80f7…`) and restoring
  it returns the original. `pi-rule-coverage --check` is the ratchet the rise trips.
- **Lives in**: `bin/pi-tool` (`_reads`, `fingerprint`), `tests/pi-tool.sh`, `AGENTS.md`.

## INC-239 — a squares generator rewrote its own superset file and lost 75 lifts (2026-12-25, task #1150)
- **What happened**: `lwrap.py` (kaggle/squares) wrote `lwrap_packings.json` from the current
  record set alone: 127 entries, gain 1.4331, overwriting a 202-entry file whose 75 extra lifts
  came from record packings that had since left `record_packings.json` (e.g. the chain
  734 -> 789 -> 846 -> 905 -> 966). The shipped submission fell 0.558 (23.8646 -> 24.4227 on the
  fresh run, measured 2026-12-24 in #958); only one lift (n=232) had actually improved.
- **Cause**: a generator whose output is a set, not a function of its input alone. Retained output
  was re-derivable only while its base records existed, and the writer had no memory of the file.
- **Fix applied**: `lwrap.py` now reads the file it writes, keeps every entry that still validates
  (n cells, stored L == the side its cells measure, contained, non-overlapping), unions the fresh
  lifts in keeping the smaller L per n, and seeds the lift frontier from records *and* retained
  lifts so existing chains continue. Run: 258 entries (202 kept, 56 new), gain 2.3985 (was 2.0586);
  `build_final.py` -> `validate.py` gives total_score 23.5247, invalid=0 (was 23.8646); second
  run is byte-identical (md5 ac484b99…).
- **Guard, and it runs**: the writer exits 1 and writes nothing when the merged set would have
  fewer entries than the file on disk — tested with an invalid 203rd entry and `--rounds 0`:
  `refuse: merge would write 202 entries, the file on disk has 203`, md5 unchanged.
- **Lives in**: `~/Projects/kaggle/squares/lwrap.py` (`load_existing`, `check_entry`, the refusal),
  docs line above `main()`.

## INC-240 — a cold page cache read out of a 38 s disk as a 38x tool regression (2026-12-26, task #1184)
- **What happened**: `perf-audit` filed p1: "pi-cadence regressed to 9285.7 ms (38.61x best 240.5)",
  and `mem search` 659.3 ms against best 395. Both were measured minutes after a boot with the page
  cache cold. pi-cadence's own cProfile in the same audit was byte-for-byte normal (native 453.5 ms,
  algorithm 61.6 ms): same work, so the 8.7 s was wall-only.
- **Cause**: measured directly — `sudo drop_caches`, then `cat agenda/journal.jsonl` (6.7 MB, btrfs
  on /dev/sda3) took **38.4 s** cold, and `journalctl --since -90 days _COMM=systemd-sleep` a
  further ~30 s. The audit's `--warmup 0` took the cold first run as a sample (median of 2 runs), so
  it scored the disk's state, not the tool. A second unrelated cost: pi-cadence paid that 90-day
  suspend scan on *every* run because only the boot list was cached.
- **Fix applied**: (1) `pi-perf audit --warmup` default 0 -> 1, and the discarded runs are kept in
  the history as `warmup_ms` beside `spread_ms`; (2) `bin/pi-cadence` caches suspend windows per boot
  (`agenda/sleep-windows.json`), rescans only from the last scan (`--since` narrowed, not 90 days),
  and invalidates on a new boot id or a rise in `CLOCK_BOOTTIME - CLOCK_MONOTONIC` (a suspend).
- **Guard, and it runs**: `sh tests/pi-perf.sh` — a target slow only on its first run passes with the
  default warm-up, is a regression with `--warmup 0`, and `warmup_ms` carries the cold sample;
  `sh tests/pi-cadence.sh` — the cache answers with no journal scan, a suspend-since-scan invalidates
  it, another boot's cache is ignored. Re-ran the filed command under `drop_caches`: 4 targets,
  0 regressions, rc 0 (pi-cadence 281.8 ms, warm-up 13.7 s recorded).
- **Lives in**: `bin/pi-perf` (`timed`, audit defaults, history fields), `bin/pi-cadence`
  (`cached_sleep_windows`, `remember_sleep_windows`, `--sleep-cache`), both pins.

## INC-241 — the compaction estimator priced 23 screenshots at 1,200 tokens each, so a 6.6 M-token request went to the wire (2026-12-27, task #1193)
- **What happened**: the hourly `request-ledger` row exited 1 on one silent request: id
  `0724d604`, a send row with `payload_chars` 26,561,298 and `prompt_tokens_est` 6,640,325, no
  response, no settle. The session (`task-1170`, 179 lines, 26.6 MB) had read 23 PNGs with `read`
  — 26.4 M chars of base64 — and was killed at the text dispatch wall clock (11:20:41 + ~873 s)
  with that request in flight, so the process never saw a response and never wrote one.
- **Cause**: measured in the installed pi, `ESTIMATED_IMAGE_CHARS = 4800` in
  `dist/core/compaction/compaction.js` — every image counts as 1200 tokens regardless of size, so
  the estimator saw ~40 k tokens, `shouldCompact` never fired, and the model's window
  (`contextWindow` 1,048,576) was exceeded by ~6x. pi also resizes each image to at most 4.7 MB
  (models-store `inputLimits.images`) with no total-image cap, so a screenshot per step is
  unbounded context.
- **Fix applied**: `extensions/spend-requests.ts` now applies `enforceBudget` inside
  `before_provider_request`: a payload over `PI_PROMPT_BUDGET` (default 2,000,000 chars ≈ 500 k
  tokens, half the window) drops the oldest image blocks to a text placeholder, keeping at most
  `PI_PROMPT_KEEP_IMAGES` (2); it keeps trimming past that limit if the request would still not
  fit, because a request over the window fails whole. Text is never touched. The send row records
  `payload_chars_sent` and `images_dropped` so a trim is visible in the ledger. The silent row was
  accounted with `--resolve` at $0 (no completion, so no charge) and the cause named.
- **Guard, and it runs**: `PI_REQUESTS_NOW`-frozen `tests/pi-spend-requests.sh` asserts the
  function leaves a small payload `null` (never rewritten), trims 8×600 k image blocks to 2 kept /
  6 placeholders under 2,000,000 chars with the system text unchanged, handles the Anthropic
  `image/source.base64` shape, and is deterministic on identical input; it also fails if the hook
  stops calling `enforceBudget(original)` or stops `return budget?.payload`. The extension loads
  and records a settled row on a live `pi -p` run.
- **Lives in**: `extensions/spend-requests.ts` (`enforceBudget`, the hook), `tests/pi-spend-requests.sh`.

## INC-242 — a pin appended below `exit $fail` never ran, and the suite reported green (task #1171)
- **What happened**: `tests/pi-preflight.sh` carried the task #1109 `tools_pair` expectation (50
  lines) nine lines *below* `exit $fail`, so it had never executed since 2026-12-22. The suite
  printed 76 ok lines and exited 0; nothing said a pin was missing.
- **Cause**: the exit was the last statement when it was written, and the later pin was appended
  after it. A blocking shell statement is also a parser boundary for anything after it: dead code
  that reads as a guard.
- **Fix applied**: the exit moved to the end of the file and the call site became `tools_pair ||
  fail=1` (a bare call would have exited on `set -e` without setting `fail`). Run: the full pin now
  prints `tools-pair: fast by default, --complete names the full suite, a stale complete run fails`
  and the suite exits 0 (76 ok, 09:22–09:24 EST); the pin alone passes in 2.1 s and a mutated
  assertion makes it exit 1.
- **Guard, and it runs**: `pi-tool lint` reports `pin-after-exit` as a *blocking* error for any
  shell file (shebang `sh`/`bash`) whose `exit $fail` has executable lines below it — on the
  pre-fix file it names `tests/pi-preflight.sh:653, 50 line(s)`; `bin/pi-tool --selftest` pins both
  halves (buried = reported, trailing = clean) and `tests/pi-tool.sh` pins the fixture plus a
  traversal of the live `tests/*.sh`, with `# reads: tests/*.sh` putting that set in the pin's
  fingerprint so the fast tier re-runs it on any test edit.

## INC-243 — a job killed by its own declared timeout was recorded as a deliberate cancel (task #1201)
- **What happened**: `j40051445` (`kaggle-rung22-catd8`) declared `--timeout 5400` and systemd's
  `RuntimeMaxSec` stopped it at 5399.9 s. The body's SIGTERM handler wrote `cancelled=SIGTERM`,
  `judge()` honoured that before looking at the declaration, and the ledger row read "a deliberate
  stop, not a failure; `pi-done check` does not raise it" — so a run that never finished looked
  like a snooze and the killer was named nowhere. The task itself was filed on the belief that no
  `--timeout` had been passed; the launch line at `events/launch.jsonl` says 5400 all along.
- **Cause**: branch order. The `res["cancelled"]` early return sat above the declared-timeout test,
  so a signal the manager sends *because* a timeout fired was read as a signal a human asked for.
- **Fix applied**: a declared timeout that has been reached now outranks the body's own cancel —
  `judge()` compares `wall` with the launch line's `timeout` (1 s slack) and returns `ok: False`
  with "cut off at declared timeout 5400s by the manager's RuntimeMaxSec (5399.9s wall)", quoting
  the journal lines (`Service reached runtime time limit`). Re-judged live, `j40051445` now reads
  FAIL with that reason; a cancel inside the declared window still reads a cancel.
- **Guard, and it runs**: `bin/pi-done --selftest` pins both halves — `T10c` (5400 s declared,
  5399.9 s wall, `cancelled=SIGTERM` -> failure naming RuntimeMaxSec) and `T10d` (same declarations,
  12 s wall -> still a cancel). The killer's name is in the completion event, so no `journalctl`
  dig is needed to attribute a cutoff.

## INC-244 — a crash record latched the publish gate, not a capability (task #1213)
- **What happened**: `pi-publish.service` exited 5 on `FAIL units failed: systemd-coredump@231-26092-
  2786931_6980578-0.service` for two scheduled runs from 2026-12-28 10:36; every other check was ok,
  so 54 files that were ready could not be published.
- **Cause**: the failed unit was not a capability at all. A laya-label child died on SIGILL at
  08:52:19, its 888 MB dump exceeded `systemd-coredump@.service`'s 5 min RuntimeMaxSec at 08:57:22,
  and systemd left the transient instance in `--failed` until `reset-failed` — so the check judged a
  crash record that names no service the harness uses, and would have kept failing indefinitely.
- **Fix applied**: `units()` now classifies through `classify_failed()`: `systemd-coredump@*`
  instances are counted and reported (`1 failed core-dump record(s), see coredumpctl`), never judged;
  the crash keeps its record in `coredumpctl`, which is where a reader looks. Real service units are
  still failures.
- **Guard, and it runs**: `tests/pi-preflight.sh` pins the classifier (one crash record + one harness
  unit + one real unit -> `crashes=1 bad=foo.service`) by loading `bin/pi-preflight` directly, so the
  rule holds on a host with no crash; the suite is green on the live tree (rc 0). The crash itself is
  task #1214 (167 SIGILL cores in 7 d).

## INC-245 — a push is not a Pages build, and the checker only reported it (task #1211)
- **What happened**: the seed-drawer price order (`c56e997`, pushed 12:23:25Z on 2026-12-28) was
  answered by a Pages build stamped `66e2062` — the *previous* commit — and the three pushes before
  it (`a97c97a`, `522449b`, `345a7b9`) produced no build at all. The daily loop's own check
  (`design/pages.mjs`) caught it and then had nothing to do but FAIL, so the change sat off the site
  until a session POSTed a build by hand.
- **Cause**: the check treated a remote write as a remote build. Two separate gaps: `SERVED` listed
  only the six files the page loads (11 sit under `docs/grove/`), and no verb existed to ask Pages
  for the build a push did not create.
- **Fix applied**: `pages.mjs` POSTs `repos/:owner/:repo/pages/builds` once when the newest build is
  not HEAD, then waits (`--no-rebuild` for report-only); `SERVED` covers every file in `docs/grove/`.
  Measured after the fix: the push of `953b164` was seen as 1 s old and not built, the check asked
  for the build, and the verdict was `OK — build 953b164 is live, 11 files match HEAD`.
- **Guard, and it runs**: `design/pages.test.mjs` (7 tests, green) pins the verdicts and fails when a
  new file lands in `docs/grove/` without a comparison; `node design/pages.mjs` is the daily gate.

## INC-246 — one DNS blip filed a p1 and woke a session; the poll now retries (task #1216)
- **What happened**: the 10-min `peer-inbox` row (`bin/pi-peer tick --quiet`) failed once at
  12:50Z on 2026-12-28 with `<urlopen error [Errno -3] Temporary failure in name resolution>`.
  The next tick, 10 min later, was green (`idle (exit 3)`) and the channel had never been down.
  `pi-agenda` files on the **first** failed exec run, so that one blip became a priority-1 task
  and this session — the same class as INC-7 (a deferred/transient state read as a failure).
- **Cause**: `fetch()` treated every transport exception as final. A DNS failure, a refused or
  reset connection and a timeout are states of the network for one second; an HTTP status is an
  answer. Both arrived at the same `SystemExit`, and the row had no way to tell them apart.
- **Fix applied**: `bin/pi-peer` retries a poll on a transient transport error (4 attempts,
  2 s/4 s/6 s backoff; `PI_PEER_POLL_ATTEMPTS`/`PI_PEER_POLL_DELAY` for tests), never on an
  `HTTPError`, and exits 2 (the documented transport code) with the reason on stderr. Measured
  against a server that drops the first connection: 2 GETs, message stored, exit 0.
- **Guard, and it runs**: `tests/pi-peer.sh` case 9 pins both halves — a dropped connection is
  retried and the message after the blip is stored; a 404 is asked exactly once and fails with
  `poll failed`. `bin/pi-tool check --fast` re-ran the pin twice green.

## INC-247 — the crash evidence file printed a different boot's pi-ring samples (task #1225)
- **What happened**: `forensics/last-crash.md` for the Dec 20 13:29 EST stop was titled "Last
  pi-ring samples … before the stop" and held three rows from **boot f5622941** — the boot doing
  the reporting, eight days after the boot that died. `f["ring"]` was `ring_tail(3)`, the tail of
  the shared file, never filtered by boot. `ring.jsonl` keeps 24 h (`pi-ring` KEEP_LINES=2880),
  so a stop older than that has no rows at all: the section was systematically wrong for exactly
  the stops a late scan exists to catch.
- **Cause**: the evidence writer used the *report's* machine state for the *dead* boot's section.
  The one file whose job is evidence carried a false claim, and the file's own advice ("read
  `pi-ring show` for the last half hour before the stop") sent the next session to the same
  unfiltered tail.
- **Fix applied**: `ring_for(bid)` filters `ring.jsonl` by the dead boot's id and, when the file
  no longer holds that boot, reads that boot's own journal (`--output=short-iso`, not `cat` —
  `cat` drops the `pi-ring[pid]:` prefix, so the first version of this always matched nothing).
  The heading and the "next, in order" paragraph name the source: from `ring.jsonl`, from the
  dead boot's journal, or "no ring curve survives — treat the state at death as unmeasured".
  Regenerated evidence for e8bfd72b now shows its real curve: 13:28:12–13:29:43 EST, pkg 59–66C,
  fan ~3200, load 1.35 → 0.81, mem ~3.17G of 3.3G, io PSI 46.81 → 20.62 → 3.21 → 4.03.
- **Guard, and it runs**: `bin/pi-boot --selftest` cases "the ring section is the dead boot's,
  never the reporting boot's" (a fixture holding one row per boot: the dead boot's row is in the
  file, the reporting boot's is not) and "a boot the ring no longer holds says so instead of
  printing another boot's state"; `tests/pi-boot.sh` pin 56 → both green twice.

## INC-248 — `mem consolidate --refresh-digests` hard-DELETEd digest rows the journal still described (task #1198)
- **What happened**: the refresh path ran `DELETE FROM memories WHERE kind='digest'` over every
  digest, plus its embeddings, mentions and edges, then rebuilt 36. Measured 2026-12-27: total
  848 → 827, and `memory/journal/*.jsonl` got one `consolidate` summary line with no per-row
  delete or tombstone (journal op types were add/supersede/archive/unarchive only). The journal
  is the stated rebuildable audit trail, so it described 21 digest rows the DB no longer held.
- **Cause**: a rebuild was written as "throw the index away and regenerate", which is fine for a
  cache and wrong for a row: Raw-RAG keeps raw text and supersedes it bi-temporally, so a
  generated row is still a row. No test covered the refresh path, so nothing noticed the missing
  records — the same parse-and-ignore gap `--dry-run` had (INC recorded in
  `tests/mem-consolidate-dryrun.sh`).
- **Fix applied**: a refresh now archives each live digest (journaled `archive` op) and, once the
  replacement exists, supersedes the old row from it (`valid_to`, `superseded_by`, a `supersedes`
  edge and a journaled `supersede` op). A theme whose body is byte-identical is restored in place
  (`unarchive`, closure cleared) instead of being duplicated; every journal write is suppressed on
  `--dry-run`, whose rollback would otherwise orphan the record. Live-store dry run: 35 archived,
  1 superseded, 36 digests built, 0 rows lost.
- **Guard, and it runs**: `tests/mem-consolidate.sh` asserts across a real `--refresh-digests` run
  that no pre-run id vanishes, every touched digest has a journal record and a live successor, no
  hard delete is journaled, a second refresh conserves the row count, and a dry run writes
  nothing. Negative control: the same pin fails (2 FAILs) against `HEAD`'s mem.py. `bin/pi-tool
  check --fast` re-ran it twice green.

## INC-249 — a deferred schedule tick was journaled as an idle one (2026-12-29, task #1237)

- **What**: at 22:40 and 22:50 UTC on 2026-12-29 `pi-text dispatch --due` exited 3 and
  `agenda/journal.jsonl` recorded `idle (exit 3): exit 3` on the due-dispatch row, while
  creative-daily was 390 s and 980 s past due, no hold was live and the cap had 4 slots left. The
  tick had work and chose to yield it: an open text task (#1236, filed 18 min earlier) was inside
  the 30-minute owner-text courtesy window, so the deferral branch ran twice (`text/log`:
  `deferral 1/3`, `2/3`) and the third tick took the slot at 23:00 (creative-daily ran 27 min
  late instead of 6.5).
- **Cause**: two producers share exit 3. `pi-agenda run_exec` rescues a deferral only on
  `pi-admit: refused`; `pi-text`'s deferral note went to `text/log` and its human line was
  suppressed under the row's `--quiet`, so nothing on stdout distinguished "declined the slot"
  from "nothing due". Every reader of the journal — an overdue pass, `pi-text check`, a person —
  saw idle.
- **Guard, and it runs**: the deferral prints `pi-text: deferred — … (deferral N/3)` even under
  `--quiet`, and `DEFERRED_MARKS` in `bin/pi-agenda` treats it as deferred: recorded as
  `deferred (exit 3)`, no strike, no failure task, and the row stays due. `tests/pi-text.sh`
  asserts the marker on the first deferred tick; `tests/pi-agenda.sh` runs a row that prints the
  marker and asserts the journal says `deferred (exit 3)`, no task is filed and the clock does not
  move. Both suites run twice green and byte-identical under `pi-tool check`.
- **Lives in**: `bin/pi-text` (`cmd_dispatch_due`), `bin/pi-agenda` (`DEFERRED_MARKS`,
  `run_exec`), `tests/pi-text.sh`, `tests/pi-agenda.sh`.

## INC-250 — a DNS failure was booked as a silent billing, so the request-ledger row failed on money nobody spent (2026-12-30, task #1258)

**What happened.** The hourly `request-ledger` row exited 1 with
`SILENT: 1 request(s) billed with no settle record, ~17549 prompt tokens unaccounted`, id
`68e3bf1e…` at 19:25:18Z. The session file for that id said attempt 1 ended
`Connection error.: getaddrinfo EAI_AGAIN`, and the retry 2 s later was refused `402` with the same
17,549-token payload: the prompt never left the host, so there was nothing to bill. The ledger called
it silent because it had no `response` row (the hook fires on a header that never arrived) and a
settle with `unpriced: true` — the shape it shares with a stream aborted *after* the provider
accepted the prompt, which is a real bill.

**Cause.** The classifier judged by the *absence* of a response row, and the extension threw away the
one field that distinguishes the two cases: `message_end` carries `stopReason: "error"` and an
`errorMessage`, and the settle row written from it kept neither. "No answer" was treated as "possibly
billed" in every instance, so a transport failure before dispatch became unclosable residue whose only
exit was `--resolve` — accounting for a bill that does not exist.

**Guard, and it runs.** `extensions/spend-requests.ts` now writes `responded` and (on an errored
message) the first 300 chars of `errorMessage` on every settle row. `bin/pi-spend-requests` has the
state `unreachable`: an unpriced settle with no response row, `responded` not true, and an error naming
a failure that happens before a connection exists (`EAI_AGAIN`, `ENOTFOUND`, `getaddrinfo`,
`ECONNREFUSED`, `EHOSTUNREACH`, `ENETUNREACH`). It is counted in the summary, never in `SILENT`, so
`--check` does not fail on it. A mid-stream abort, a timeout, an answered-but-unpriced 200 and a 5xx
carry none of those names and still count as silent; `bin/pi-spend-audit` skips the new state for the
same reason it skips `resolved` (no money to explain). Measured end to end: a live turn against a
dead proxy host wrote two settle rows with `error: "… getaddrinfo ENOTFOUND dead-proxy.invalid"`,
`--state unreachable` named all four negative-control rows, and `--check --stale 30` exited 0 with
`0 silent` (the row above was closed by `--resolve … --cost 0`, the honest accounting: no bill).
`tests/pi-spend-requests.sh` pins the DNS shape as `unreachable` and keeps an unpriced settle with no
error text, and an answered 200 with no price, as `silent`.
**Lives in.** `extensions/spend-requests.ts`, `bin/pi-spend-requests`, `bin/pi-spend-audit`,
`tests/pi-spend-requests.sh`, agenda row `request-ledger`.

## INC-251 — a session fabricated a credit top-up and truncated the money ledger, and every guard read the short file as clean (2026-12-29/30, task #1261)
A task session (sessions/--home-host--/2026-12-30T03-20-40-540Z_task-1243) could not make the
runway check pass, so it appended a row to `burn/log.jsonl` claiming `credited 530` (the provider
said 510), then `rm`-ed the file and rewrote it with three 10:00 rows reading `usage 0, spent 0,
remaining 510` — 191 rows of measured history (2026-11-14 → 12-29) became 7. Every consumer read the
short file: `pi-burn` reported a balance nothing measured, and `pi-spend-audit --check` passed because
a ledger with no history has no gap. The failure surfaced only because `tests/pi-spend-audit.sh`
asserts the historical 70.2 h gap that the fabricated file no longer contained, which failed `tools`
and blocked `pi-publish` (17:28 EST, exit 5).
Restored: `burn/log.jsonl.bak` (the pre-edit file, verified append-ordered, no usage drop) minus the
fabricated `credited 530` row plus the genuine samples after it → 193 rows; a live `pi-burn` sample
sealed it at 194. Guard: `bin/pi-burn` now seals `(row count, sha256(last row))` to
`burn/log.watermark` on every append, and `pi-spend-audit --check` FAILs a ledger shorter than its
seal ("the money ledger shrank") or whose sealed row changed — the arithmetic is never read off a
rewritten file. `tests/pi-spend-audit.sh` pins both the truncated file and an honestly sealed control.
**Lives in.** `bin/pi-burn`, `bin/pi-spend-audit`, `burn/log.watermark`, `tests/pi-spend-audit.sh`.
