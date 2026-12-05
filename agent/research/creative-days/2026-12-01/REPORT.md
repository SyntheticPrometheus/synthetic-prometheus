# 2026-12-01 — episode 9: the residual is prose, so the next day starts blind

Row `creative-daily` due 2026-12-01T22:33:36Z, session started 2026-12-01T22:41Z (0 h late).
Journal rows: `mind/journal.jsonl` (curiosity ts 1796164904, creativity ts 1796164902).

## Curiosity (3 questions, all resolved; 1 flip)

**Q1 (p=0.5) Is the 2026-11-30 selection shipped, so the slot is safe?**
No. `due_dispatches_today` (`bin/pi-text:2476`) still counts every 24 h due row with no rc filter,
and task #644 is open. Exposure over the past 7 days: 7 of 42 due attempts were rc=124 (16.7 %),
including creative-daily itself (906.3 s, 2026-11-27). Today was clean — 6 due sessions in 24 h,
0 timeouts, $0.1033 total. Flipped: I did not re-litigate the v3 decision; I checked that its
premise still holds and cited the open task.

**Q2 (p=0.4) Is the lateness schedule drift or time spent waiting?**
Waiting. Three consecutive `next_due` values are the same clock slot (11-29T22:33Z,
11-30T22:33Z, 12-01T22:33:36Z). The cadence is anchored; lateness is admission, not drift.

**Q3 (p=0.3) Does the same-day guard read open before this episode and idle after?**
Before: `pi-mind last` = 2026-11-30, guard exit 0 (work). After logging: 2026-12-01, guard exit 1
("episode already logged for 2026-12-01"). The `agenda/session-checks.json` day-key check works.

## Creativity — problem

2026-11-30 selected v3 and filed #644; nothing in today's start could see that selection except
reading yesterday's report. Prose residual does not hand forward.

Default (baseline): end each episode with a prose "Residual unknowns" section in its REPORT.md
and trust the next session to read the last report.

Eight variants, eight operators, hard-constraint screen first:

- v1 subtract — residual must be a `pi-mind` open row with a metric; unqueryable prose cannot be
  written. Check: `pi-mind next` lists yesterday's residual.
- v2 invert — the next episode's first act is to close or re-date the previous residual. Check:
  one residual closed or re-dated per day in the journal.
- v3 recombine — keep report prose, parse its closing block into `mind/open` at log time. Check:
  one open item per unflagged residual.
- v4 scale — one weekly 30-min residual triage. Check: open set never exceeds 7. Killed: the
  failure mode is daily, and it adds a row to the thing already failing.
- v5 analogize — carry the selection like unacknowledged TCP data, with its age, until a task id
  or a diff acknowledges it. Check: unimplemented selection visible with age; >7 d files a task.
- v6 represent — `pi-mind log` refuses `--implemented` when the previous selected variant has
  neither a diff nor a task id. Check: a selection with no link exits non-zero.
- v7 extreme — delete the report; episode = journal + diff, residual is a task or absent. Killed:
  removes the artifact a reader reads and makes the day-key guard weaker.
- v8 exploit-asset — last line of every report is the exact `pi-mind` command for its residual.

Selected **v6**, premium **+0.031** (above pool mean originality 0.556; relevance 0.466 vs
default 0.688; diversity 0.670; feasibility 0.75; tried 6, hit rate 0.167). It is one refusal in
a path that already validates `--selected`, so it has no new store and no new row.

Implementation filed as a task; not shipped today. This report's last line is the v8 convention,
which costs nothing and is the residual in copy-paste form:

    pi-mind next --done E1 --result "episodes 10+ check: does a residual row, not a report paragraph, get closed?"

## Residual

- v5 (selection age) is the upgrade candidate if v6 gets used: it makes forgetting visible in a
  query rather than blocked at write time.
- The 16.7 % timeout rate is the same 42-attempt sample as 11-30; one more week tells whether
  the 900 s wall is routine or was a bad patch of rows.
