# comment-deletion-ratchet

status: done
date: 2026-12-01
method: seeds -> hops -> primary sources; every claim carries an id, and gaps are named as gaps

## Research
- `x-2123798388227403983` Matt Pocock, "Prompt of the day" (2026-11-30, x.com/mattpocockuk/status/2123798388227403983): categorise every comment as Tautology / Excuse / Stale / Decision Record, delete the first three, file an issue per excuse, move the last to a record, add a comment lint with a ratchet. His verdict: "comments considered harmful". Reached here through two blog posts that quote it (`marginalia-ryanguill`, `marginalia-goulven`), because X is bot-walled and Nitter is suspended (`x-legal-notice`).
- `gh-anabasis-skill` s-smits/anabasis `.claude/skills/delete-comment/SKILL.md`: the ratchet is a per-file TSV ceiling enforced by a lint rule (`ana/no-comments`); files absent from the TSV are locked at zero, and a ceiling that is *stale after deletions* is also a failure. That two-sided ratchet is the detail my first design missed.
- `gh-mind-free-skill` luisroquette-labs `delete-comment/SKILL.md`: five steps, and two rules worth keeping verbatim — count comment lines with a language-aware parser (not `grep '#'`, which counts markers inside strings), and "do not use comment text as proof that the implementation is correct".
- `x-2126843710579048887` the same pass restated by a second account a day later: the spread is real, the underlying claim is not independently measured.
- `prior-lauren-tan` (already cited in `bin/pi-justify`): a model justifies a hack in a comment, so the *excuse* class is exactly the class this tree already scores — which is why pi-comments does not re-litigate it.
- GAP: no third-party replication found from this host today (arXiv and OpenAlex API calls returned nothing usable, `openalex-empty`). The effect claim — comments mislead agents — has no measured study behind it here; what is measured is that stale and tautological comments are *deletable without behaviour change* (below).

## Tangential (2x)
- tangential: ruff/flake8-eradicate-class lint rules for shell and python — from comment-deletion-ratchet — could delete `bin/pi-comments`'s 150-line regex classifier if a maintained linter grew the four buckets; today none does, and a linter that cannot name "decision" would ratchet the wrong number.
- tangential: ADR directories as the home for the decision bucket — from comment-deletion-ratchet — 182 decision blocks live inline in this tree; an `docs/adr/` index could replace them, and the named risk is that an ADR nobody links rots faster than the comment it replaced (pi-preflight's `stale links` already scores exactly that failure).

## Systems impact
- `bin/pi-comments` — create — evidence `x-2123798388227403983`, `gh-anabasis-skill` — deterministic four-bucket audit + ratchet; the mechanical half of the prompt, so the judgement stays with a reader.
- `tests/comments-baseline.json` — create — evidence `gh-anabasis-skill` — the number the ratchet moves; 0 after the deletion pass below.
- `tests/pi-comments.sh` — create — evidence `gh-mind-free-skill` — pins the four buckets, the string-vs-comment case, and both ratchet refusals.
- `bin/pi-preflight` — change — evidence `gh-anabasis-skill` — a `comments` check that blocks publish on debt over baseline.
- `agenda/schedule.json` — create a row `comments-audit` (7d) — evidence `skills/research-to-ship` — the cadence; a guard nobody runs is decoration.
- `bin/pi-done` — remove one comment — evidence `x-2123798388227403983` — the tautology `# a record from before the split`, restated by the `reason` string two lines below.
- `AGENTS.md` — change — evidence this digest — one line in Engineering defaults, so the rule is loaded in every session rather than discovered.

## Loops
- loop: comments-ratchet — metric: `bin/pi-comments . --check tests/comments-baseline.json` prints `comments N/0 sheddable` — falsifier: the count rises and the check still passes, or a deletion changes a test's verdict — guard: `bin/pi-preflight comments` (blocking) + agenda row `comments-audit` (7d) — cadence: `comments-audit` every 7d — probe: $HOME/.pi/agent/bin/pi-comments $HOME/.pi/agent --check $HOME/.pi/agent/tests/comments-baseline.json
- loop: excuse-class — metric: `bin/pi-justify . --json` total against `tests/justify-baseline.json` (3) — falsifier: an excuse comment is deleted instead of being tested — guard: `bin/pi-preflight justify` — cadence: the existing `justify` preflight check — probe: $HOME/.pi/agent/bin/pi-justify $HOME/.pi/agent

## Debate
- FOR: a comment that repeats the code is read twice and trusted once; a stale one is worse than nothing because an agent believes it, and the measured cost here was small (4 deletable lines) precisely because the tree is already scored — the ratchet is what keeps it small as three sessions a day add code.
- AGAINST: this tree's comments are the product (11 lines of measured rationale per tool, and `pi-preflight`'s `references` check exists because prose cites paths); a "no comments" lint applied literally would delete the evidence and keep the code — the failure Matt's own prompt avoids by keeping a Decision bucket, and the one an over-eager classifier would commit.
- decision: keep — because the mechanical buckets (tautology 4, stale 0) fell to 0 with no test change, while the judgement buckets (excuse 13, decision 182) were left untouched and stay with pi-justify and a reader. The number that decided it: 0 regressions across `tests/pi-comments.sh` (6 ok), `pi-tool check` (identical twice), `pi-tool lint` (0), and `pi-preflight comments` (ok).

## Test
- red: `printf '# echo hi\necho hi\n' > bin/zz-scratch` then `bin/pi-preflight comments` -> `FAIL comments pi-comments: debt 0 -> 1: a comment repeats the code or names what is gone — delete it, or lower the baseline` (exit 1); after `rm`: `ok comments comments 0/0 sheddable`.
- green: `bash tests/pi-comments.sh` -> 6 `ok` lines, including `ok the ratchet refuses to grow and --check fails it`; `bin/pi-tool check pi-comments` -> `ok pi-comments` (two runs, diffed); `bin/pi-tool lint bin/pi-comments` -> `0 error(s), 0 warning(s)`.
- tester: `self` — technique: fault — an injected tautology failed `pi-preflight comments` (exit 1), an unreadable baseline returned exit 2, and the row exits 1 on a rise; `pi-probe run` survived on both registered probes (`comments 0/0 sheddable`, `justify total=0`).

## Implementation
- path: `bin/pi-comments` — check: `bin/pi-comments . --check tests/comments-baseline.json` — status: done
- path: `tests/pi-comments.sh` — check: `bash tests/pi-comments.sh` — status: done
- path: `bin/pi-preflight` (check `comments`) — check: `bin/pi-preflight comments` — status: done
- path: `agenda/schedule.json` (row `comments-audit`) — check: `bin/pi-agenda show | grep comments-audit` — status: done
- path: `AGENTS.md` (Engineering defaults) — check: `grep -c pi-comments AGENTS.md` — status: done
