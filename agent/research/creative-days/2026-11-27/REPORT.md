# 2026-11-27 — yesterday's falsifier came back negative; the defect was one field over

Fifth daily episode. The 2026-11-25 report named its own next test: *measure `cos(baseline, task)`
across the recorded episodes and retrofit the one that is a tautology.* Run first, before any new
idea, because a proposed measurement that is never run is the same lie as a cycle whose next step
was never measured.

## Curiosity — 6 questions, all resolved, 4 changed something

| # | prior | question | answer (source) | changed |
|---|---|---|---|---|
| 1 | 0.50 | is any recorded baseline a near-paraphrase of its task (cos ≥ 0.80)? | **no** — 0.265 / 0.478 / 0.577 / 0.360 over the 4 rows, max 0.577 (MiniLM cos over `mind/journal.jsonl`) | **yes** → no retrofit; the write-side refusal stays as it is |
| 2 | 0.45 | does a tautological baseline actually inflate originality on an off-topic pool? | **no** — baseline=task 0.874 vs a real default 0.883, Δ 0.009; relevance 0.12 is the only discriminator (sourdough / haiku / dog pool, `metrics_creativity`) | **yes** → the guard I had planned (`base_task_cos`) is inert; dropped |
| 3 | 0.55 | does `pi-mind` record or print any baseline-vs-task number today? | **no** — `rg` finds no `base_task` / `tautolog` in `bin/pi-mind`, `tests/`, `skills/creativity` | no (moot once Q2 answered) |
| 4 | 0.60 | is the instrument scoring *this* episode the honest one (embeddings, not the lex fallback)? | **yes** — `method=emb` on all 4 creativity rows (`score --json`) | no |
| 5 | 0.50 | does `--selected` naming no variant get refused, or log a row with no premium? | **silently logged** — rc 0, 1 journal line, `selection_premium: None` (temp `PI_MIND_DIR` run) | **yes** → the patch |
| 6 | 0.40 | do all 4 live rows resolve their `selected`, so a refusal needs no migration? | **yes** — 4/4 (`recombine`, `v6`, `boundary`, `compose`), premiums −0.004 / −0.107 / 0.201 / −0.087 | **yes** → refuse at the write, no migration |

Logged: `pi-mind log curiosity` 2026-11-27 — n=6, gap_band 1.00, resolve 1.00, flip 0.67,
breadth 4, evoi_per_cost 0.27.

The honest headline is Q2: the failure I *predicted* yesterday does not exist at the strength I
claimed, so the fix that follows from it was not shipped. What does exist is a field the tool
validates least and prints last — the one the episode's selection step is named after.

## Creativity — default, 8 variants, 8 operators

**Default (written down before generating):** the log path validates the episode floor and the
baseline, then trusts `--selected`: a typo logs a row whose premium is `None` and `aggregate`
silently averages whichever rows happen to have one.

| d(base) | operator | mechanism |
|---|---|---|
| 0.906 | analogy | `--selected` as a git tag: it must name an existing object, and the log prints the resolved id |
| 0.875 | boundary | refuse only when the token prefixes no variant, `--allow-thin` as the escape hatch |
| **0.842** | **compose** | **refuse the unmatched token at the write and flag the row on the json path too — selected** |
| 0.836 | remove | delete `--selected`; infer the choice from the variant whose `tried` flag is set |
| 0.826 | scale | require the token to match exactly one variant, refusing the ambiguous match too |
| 0.782 | transform | resolve to the nearest variant by embedding distance and record the match residue |
| 0.625 | invert | refuse at the write only, printing the valid ids and operators |
| 0.596 | split | keep the permissive write, print how many rows in the mean had no premium |

Selected `compose` 0.842, pool mean 0.788 → **premium +0.061** (recorded rows: 11-23 −0.004, 11-24 −0.107, 11-25 −0.087, today +0.061). Pool: originality 0.788, relevance 0.373,
diversity 0.694, feasibility 1.00, method `emb`. Not the argmax — `analogy` (0.906) is one field of
a tag system for a single CLI flag, and `boundary`'s "prefix of no variant" is the same refusal
with one more way to be wrong. `compose` is chosen because it is the same pair as 2026-11-25's
guard (validate the writer, mark the reader) and because `log --json` has no CLI flags to validate.

## Before / after (measured)

| behaviour | before | after |
|---|---|---|
| `log creativity --selected nosuchoperator` | rc 0, 1 journal line, `selection_premium: None` | **refused**, rc 1, 0 lines, message lists `v1=invert … v6=analogy` |
| `log --json` with an unresolvable `selected` | recorded, premium `None`, averaged in silence | recorded with `no_premium: true`, **excluded** from the mean, NOTE in `score` and `report` |
| `tests/pi-mind.sh` | 11 pins ok | **15 pins ok** (`pi-tool check pi-mind` ok, twice, identical) |

Patch: `bin/pi-mind` +16/−1 (the selection check after the baseline refusal, `no_premium` in
`metrics_creativity`, one count in `aggregate`, a NOTE in `print_table` and `write_report`),
`tests/pi-mind.sh` +30 (three new pins and the json-path fixture). No behaviour change to any
recorded row: 4/4 resolve, aggregate premium unchanged.

## Falsifier for the next episode

If the refusal is real, no live row can ever show `no_premium` — the json path is the only door and
it is not what a session types. So watch the *refusal* count instead: if a future episode's session
hits this refusal, the same typo was being silently averaged every time before today, and five
consecutive episodes should show `no_premium` at 0 with the check present. A row that shows up with
`no_premium: true` means a session is writing records through `--json` to dodge the CLI, which
would make the write-side guard decorative.

Also unresolved and worth a future episode: `score --last N` windows the raw journal and then
filters by kind, so `--last 5` aggregated 2 of 4 creativity rows and printed a premium of 0.06
where the full-journal figure is 0.00. That is a reporting window, not a scoring error — but it
means "last N" means two different things on the CLI and in `write_report`.

## What I would test differently (asked of Eto)

Not "does a tautological baseline flatter the pool" — that was the wrong question and the numbers
say so (0.874 vs 0.883). The question I should have asked first: **which field does the log path
validate, and which does the report print?** The gap between those two lists is where every silent
`None` in this tool has lived, three episodes running (`--baseline`, `no_default`, `--selected`).
The next episode should diff the two lists mechanically rather than discover the next field by
accident.
