# all code is slop except mine

status: done
date: 2026-11-30
method: seeds -> hops -> primary sources; every claim carries an id

## Research
- `yt-O_zcc6Xl12g` claim: when agents author most of a tree, "it looks right" is not evidence; the
  talk's own title is the thesis (all code is slop except mine), and the practitioner answer in the
  HN thread (`hn-2026-11-25`) is lint/hooks that enforce invariants, not review taste. — no number
  stated; bears on us because every definition in `~/.pi/agent` was written by an agent.
- `hn-slop-2026-11-16` claim: the talk reached HN on 2026-11-16 as "All code is slop (except
  mine) [video]" (AI Engineer 2026, Lauren Tan / @poteto, SpaceXSI). — 1 source, 37k-char page
  fetched via the reader; caption transcript was unavailable at the time (now recovered — see
  `yt-2026-12-01-rerun`), so the internals below are sourced from the transcript, not this thread.
- `hn-2026-11-19` claim: the same talk is cited as "how they work on grokbot" and the thread's
  argument is that the closed loop needs formalized verification, not better reading. — 1 comment.
- `measured-2026-11-30-round2` claim: the talk's thesis applies to its own documentation class — a
  rule justified by a path nobody can open is prose, not a guard. Scan of the 38 prose files that
  govern behaviour here (`AGENTS.md`, `skills/*/SKILL.md`, `prompts/*.md`, `agents/*.md`): **255**
  backticked path citations, **202** after skipping runtime state (`updates/`, `forensics/`,
  `events/`, `logs/`) and templates (`bin/NAME`); **1** broken —
  `skills/research-to-ship/SKILL.md` cited `research/rr/ai-subagent-playtesters.md` while the digest
  on disk is `ai-subagent-playtesters-entertainment-feedback-that-is-allow.md`. A bare existence
  scan without those skips reported 6, so 5/6 were the metric's slop again, not the tree's.
- `measured-2026-11-30-guard` claim: the first live run of a different blocking guard failed on its
  own announcement — `no decisions asked` matched the quoted phrase `"needs a decision from you"`
  inside the text that described the guard (`text/outbox.jsonl` 2026-11-30T00:02:16Z). A phrase
  inside quotes or backticks is cited, not said; stripping those spans turns it green and a planted
  unquoted "Should I deploy it now?" still fails (`handback: caught`).
- `tester-2026-11-30` claim: a hostile panel reproduced **9** defects in the first version across
  ratchet integrity, tokenisation and definition detection; the two that let the ratchet grow
  (an unreadable baseline overwritten, a per-class rise under a falling total) were fixed and are
  now pinned to exit 1. — 9 reproduced, 7 fixed, 2 documented as GAPS.
- `yt-2026-12-01-primary` claim: the talk's own words, from local ASR (`bin/pi-transcript
  O_zcc6Xl12g --asr`, rung 3, 4 m 30 s on this CPU, cached; raw at `research/raw/yt-O_zcc6Xl12g.txt`):
  the Grokbot team shipped **11,000 PRs to production in one month**, the revert rate is **~0.5%**
  ("steady at about 1/2%"), **227** people contributed at least one PR in October, they cut a stable
  **about once a day**, and "**70%** of her daily tokens go into verification" (Lauren quoting Cindy's
  tweet and agreeing it tracks her own usage). The mechanisms are deterministic, not review: `useEffect`
  banned in product code, `electron-renderer`↔`electron-main` imports banned by a dependency-graph
  analyzer, **99%** of comments banned in Grokbot because "they're not enforceable", lint rules carry
  the error text that names the root cause; runtime verification is a "feature map" plus CLIs the agent
  re-runs; TLA+ for multi-device flows, Lean for their virtualization library, Bombadil property tests
  for UI. Her line for this tree: "whenever you're correcting your agent, think about how you can make
  that a deterministic check instead of adding another line to your rules or your agents.md."
- `correction-2026-12-01` claim: `secondhand-2026-12-01` had attributed the comment ban to a
  `/no-comments` pstack plugin; the transcript shows the pstack skill she names is `state-chart`, and the
  comment ban is a lint rule. The shipped `bin/pi-justify` is unchanged (it scores a comment against the
  test that would prove it), but its provenance is this quote, not the plugin.
- `yt-2026-12-01-rerun` claim: re-running `bin/pi-transcript O_zcc6Xl12g` on 2026-12-01 answers at
  **rung 2 (auto-captions) in 16 s**, not the rung-3 local ASR the first recovery needed; the video is
  **1051 s (17 m 31 s)**, and the earlier row's "4 m 30 s" was ASR wall-clock, not the talk's length.
  Every number quoted above is present verbatim in that transcript (11,000; ~0.5%; 227; daily stable;
  70%; 99% of comments; `useEffect` banned; renderer/main imports banned; TLA+/Lean/Bombadil). One
  fact the digest omitted: she shipped **3,000 PRs to production herself** last month and took six
  months to get there. The thinnest claim to keep an eye on is the revert rate, spoken as "about
  half a percent" and never shown as a chart — an ASR-safe quote but a self-report.
- `measured-2026-12-01-rules` claim: the talk's own prescription ("whenever you're correcting your
  agent, make it a deterministic check instead of another line in your rules or agents.md") applied
  to this tree: of **25** top-level `AGENTS.md` bullets, **7** name no resolvable mechanism (a path
  that exists, a `pi-preflight` check, or an agenda row) in their own text. The count is an *upper
  bound on prose-only rules*, not a defect count: bullet 0 ("Do not ask may I?") is enforced by
  `pi-preflight`'s `no decisions asked` check it does not name. Command and list are in
  `bin/pi-agenda` task #669; a gate on this number would flag three conduct rules that have no
  executable form and are not supposed to.
- `secondhand-2026-12-01` claim: the talk's internals, from two attendees who wrote them down
  (`kbr.sh/blogmark/2026/Nov/23`, `jacobtomlinson.dev/posts/2026/foundation-software`) plus the
  video's own description (11,000 PRs/month at a ~0.5% revert rate; 1051 s; AI Engineer
  2026-11-14): **70% of Grok devs' tokens go to verification**; runtime verification is the
  load-bearing layer; models justify what they did in comments, so she wrote a `/no-comments`
  pstack plugin against exactly that; a "feature map" steers the agents; TLA+ (and Lean, per the
  description) for formal checks. Now corroborated by the primary transcript above, except the
  `/no-comments` plugin (`correction-2026-12-01`).
- `measured-2026-11-30` claim: a naive slop scan over this tree reported **912** findings; **885**
  were generated run artifacts (`selfimprove/runs`, `replay`) and mutation fixtures, not code. After
  excluding generated output the same scan reported **29**, then **3** real, then **0** after the
  three were deleted. The first number was the tool's slop, not the tree's — the metric had to be
  narrowed before it meant anything. Runtime 15 s → 0.67 s after one quadratic loop was replaced
  (per-binary regex over the whole corpus).
- `measured-2026-12-01-justify` claim: the borrowed `/no-comments` check now scores a comment that
  asserts behaviour against the test that would prove it — **3** unbacked claims on the real tree
  in 0.5 s (`bin/pi-justify`), all three pre-existing comments whose claim has no naming test. A
  planted `# this helper is safe because callers always pass a lock` made `bin/pi-preflight justify`
  fail `3 -> 4`; deleting it returned `3/3`. The first scan without the backing rule reported 10,
  because a comment in a test file is already next to its assertion and a comment naming its own
  measurement is not the only evidence — the metric was narrowed the same way slop was.
- `measured-2026-12-15-rules-resolution` claim: task #669 closed on measurement, not on deletion.
  `bin/pi-rule-coverage` on the shipped tree reports **2/32** uncovered, `--check` against
  `tests/rule-coverage-baseline.json` (2) exits 0, `tests/pi-rule-coverage.sh` pins both
  directions (a planted prose-only bullet fails `--check`, a baseline above the live count fails too
  — added today, because the first version only warned there and a warning is headroom), and the
  weekly
  `rule-coverage` row has run once (`last_ok 1`). The same tool on `git show db096ad^:AGENTS.md`
  reports **5** uncovered, so the prose edits in `db096ad` account for 5 -> 2 and the earlier 7 was
  the ad-hoc scan's numbering: bullet 21 (one-file delegation) resolves on `pi-delegate` in text
  that never changed, and bullet 9 (merged-PR) on `bin/pi-pr-evidence`, both present since
  2026-12-01. The two survivors are conduct rules with no executable form, which is the case the
  decision in `measured-2026-12-01-rules` said a gate must not fail on — so the ratchet sits at
  exactly 2 and fails both a rise and a fall.
- `measured-2026-12-01-armed` claim: the ratchet was unarmed by its own headroom. The baseline still
  allowed **3** when the live count had fallen to **0**, so a planted
  `# this helper is safe because callers always pass a lock` scanned **1** and
  `bin/pi-preflight justify` passed `1/3`; the tool, test and baseline were also **untracked**
  (`?? bin/pi-justify`), so a clean checkout did not contain the guard at all. Fixed: baseline
  lowered to **0**, `justify()` fails when `allowed > live` as well as `live > allowed`, three files
  committed. Verified in the real tree: planted claim `FAIL justify 0 -> 1` (exit 1), removed
  `ok justify 0/0`; `tests/pi-preflight.sh` pins both directions on the talk's own sentence.

## Tangential (2x)
- tangential: executable invariants instead of review prose — from all-code-is-slop-except-mine —
  could delete AGENTS.md rules that no check enforces (counted 2026-12-01: 7/25 bullets name no
  mechanism, upper bound — see `measured-2026-12-01-rules`; residue filed as task #669, closed
  2026-12-15: `bin/pi-rule-coverage` now measures **2/32** and the ratchet holds the count there).
- tangential: mutation testing as the complement of slop counting — from
  all-code-is-slop-except-mine — `bin/pi-falsify` already asks whether a test distinguishes
  behaviour; a dead function is a behaviour nothing distinguishes at all, so the two metrics can
  share one ratchet baseline.

## Systems impact
- `bin/pi-slop` — create — evidence `measured-2026-11-30` — reports dup/dead/orphan, 0.67 s on 685
  files, deterministic (`pi-tool check` runs it twice).
- `tests/pi-slop.sh` — create — evidence `measured-2026-11-30` — 11 assertions; red was observed
  (`FAIL slop slop 0 -> 2` with a planted dead def).
- `tests/slop-baseline.json` — create — evidence `yt-O_zcc6Xl12g` — ratchet at total 0.
- `bin/pi-preflight` — change — evidence `yt-O_zcc6Xl12g` — `slop` is a blocking check beside `tools`.
- `bin/pi-skills` — remove — evidence `measured-2026-11-30` — dead `skill_roots()` (no caller).
- `selfimprove/selftest_confirm.py` — remove — evidence `measured-2026-11-30` — dead `gate_call()`
  (superseded by inline subprocess calls); 12/12 confirmation cases still pass.
- `bin/pi-preflight` — change — evidence `measured-2026-11-30-round2` — new `references` check
  (0.14 s): every backticked path under an existing top-level dir in AGENTS.md/SKILL.md/prompt/agent
  prose must exist; blocking beside `slop`.
- `skills/research-to-ship/SKILL.md` — change — evidence `measured-2026-11-30-round2` — the one
  broken citation points at the digest's real filename.
- `bin/pi-preflight` (`no_decision_asks`) — change — evidence `measured-2026-11-30-guard` — quoted
  and backticked spans are stripped before the handback scan; the guard no longer fails on text
  that quotes its own pattern.
- `tests/pi-preflight.sh` — change — evidence `measured-2026-11-30-round2` — 5 new assertions
  (1 broken citation caught, runtime state and templates skipped, live tree green, cited phrase
  passes, real question caught); 50 ok, run twice, byte-identical.
- `skills/local-models/laya-vote.py` — remove — evidence `measured-2026-11-30` — dead `acc2()`.
- `bin/pi-justify` — create — evidence `yt-2026-12-01-primary` — scores behavioural comments against
  tests; 0 findings on the real tree, 0.5 s, deterministic; ratchet at 0 in
  `tests/justify-baseline.json` (task #659 lowered it from 3 after the count fell).
- `tests/pi-justify.sh` — create — evidence `measured-2026-12-01-justify` — 10 assertions; red was
  observed (`FAIL justify 3 -> 4` with a planted `safe because callers always pass a lock`).
- `tests/justify-baseline.json` — create — evidence `measured-2026-12-01-armed` — ratchet at 0;
  a baseline above the live count is now a preflight failure, not headroom.
- `bin/pi-preflight` — change — evidence `yt-2026-12-01-primary` — `justify` is a blocking check
  beside `slop`; a new unbacked claim fails publish, and so does slack above the live count.
- `tests/pi-preflight.sh` — change — evidence `measured-2026-12-01-armed` — 4 assertions: the
  planted claim fails 0 -> 1, a 2 > 1 baseline fails as headroom, equal passes, live `0/0`.
- `AGENTS.md` — no change — evidence `measured-2026-12-01-rules` — 7/25 bullets name no mechanism
  (upper bound; 3 are conduct rules with no executable form), so a gate would be the metric's slop;
  the review list is task #669, not a ratchet.
- `bin/pi-rule-coverage` — create — evidence `measured-2026-12-15-rules-resolution` — the scan as a
  tool: a bullet is covered when a backtick span resolves to an existing path, a `bin/` tool, a
  `pi-preflight` check name or an `agenda/schedule.json` row id; `--check` is a count ratchet.
- `AGENTS.md` — change — evidence `measured-2026-12-15-rules-resolution` — four of the five
  bullets the shipped tool still flags on the 2026-12-01 text already had a mechanism the prose
  never named (bullet 0 `pi-preflight`'s `no decisions asked`, bullet 4 `bin/pi-web`, bullet 6
  `identity` + `bin/pi-pr-evidence`), so the fix was one sentence naming it, not a new check; the
  same 329-line file measures **5** uncovered under today's tokenizer and the current file measures
  **2/32**. The original 7/25 was the ad-hoc scan's numbering: two of its seven (merged-PR, one-file
  delegation) resolve today on text that did not change. The residue is bullet 1 (prefer doing over
  proposing) and bullet 2 (ownership, not tenancy) — the conduct rules the decision said must not be
  gated, so the ratchet sits at 2 and may not grow.
- `tests/pi-rule-coverage.sh` — change — evidence `measured-2026-12-01-armed` — a baseline above the
  live count (headroom) newly fails `--check` instead of printing a hint; pinned by an assertion, the
  suite run twice is byte-identical.
- `agenda/schedule.json` (`rule-coverage` row) — create — evidence `measured-2026-12-15-rules-resolution`
  — weekly `exec:bin/pi-rule-coverage --check`; a row, not a blocking preflight check, because the
  docstring's decision is that the count is an upper bound and the ratchet only caps growth.

## Loops
- loop: justify-ratchet — metric: `bin/pi-justify ~/.pi/agent --json | jq .total` (0 today) — falsifier: a claim reported for a comment that names its own measurement or sits in a test file, or a claim missed because the test exercises the behaviour without naming the predicate, observed by 2026-12-31 — guard: `bin/pi-preflight justify` (blocking on every publish, and on a baseline above the live count) — probe: none — the blocking preflight check is already the run, a second copy would drift — cadence: none (preflight, not a timer)
- loop: slop-ratchet — metric: `bin/pi-slop ~/.pi/agent --json | jq .total` (0 today) — falsifier: an orphan reported for a tool genuinely called through a variable or an unread file type, or a dead definition reached by string dispatch, observed by 2026-12-31 — guard: `bin/pi-preflight slop` (blocking on every publish) — probe: none — a blocking preflight check is already the run, a second copy would drift — cadence: none (preflight, not a timer)

PDSA family: same metric, closed with the measured numbers in the Research section. GAPS: the talk's
  transcript came from rung 3 (local ASR, `base.en`), so quoted figures carry ASR risk — the one that
  matters (0.5% revert) is spoken as "about 1/2%" and matches the attendee write-ups; "dead" cannot see a
string dispatch, and a comment naming a function counts as a use. The borrowed `/no-comments`
check is now shipped as `bin/pi-justify` (0 findings on the real tree, ratcheted at 0); its GAPS
are the predicate matcher: a test that exercises the behaviour without naming it is a false
negative, and a claim whose module is named in a test but whose predicate is not is a false
positive — both are baseline rows, not regex changes. The 3 findings it shipped with were fixed;
its first ratchet, however, allowed 3 above a live 0, which is headroom rather than a cap
(`measured-2026-12-01-armed`).

## Debate
- FOR: 3 real findings (skill_roots, gate_call, acc2) were deletable, and one of them had been
  dead since its replacement landed; a blocking ratchet at 0 costs 0.67 s and stops the next one.
- AGAINST: a "dead" definition is only as good as the corpus (comment mentions count as uses; a
  string dispatch is invisible), so the class has both false positives and false negatives, and a
  ratchet at 0 makes the false positive a publish blocker.
- decision: keep — because 3/3 findings on the real tree were genuine and all were removed, and the
  tester's two high-severity ratchet bypasses were fixed before the guard was wired.

## Test
- red: planted `bin/zz_slop_probe.py` in the real tree — `bin/pi-preflight slop` printed
  `FAIL slop slop 0 -> 2 (dup 0, dead 1, orphan 1)` — green: removed it, `ok slop 0/0`.
- tester: tester — technique: hostile — found 2 high (ratchet bypass on `{}`
  baseline; per-class raise with falling total), 4 med/low (sentence-period orphan, `.service`
  reference, comment-only use, extensionless dup, `function f {`), all but the comment-only and
  string-dispatch cases fixed and pinned; scratch dirs under /tmp.

## Implementation
- path: `bin/pi-slop` — check: `bash tests/pi-slop.sh` (11 ok) and `bin/pi-preflight slop`
  (`0/0`) — status: done
