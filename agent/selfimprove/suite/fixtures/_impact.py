#!/usr/bin/env python3
"""impact-audit — counterfactual rule attribution over the audit-mix bulk (cycle 18, agenda #379).

Why this class: every fully specified deterministic class so far saturates at base 1.0 (cycles
10, 11, 12, 15, 16, 17). A one-pass fold answers `audit-mix`; attribution asks for the fold to be
re-derived four times with one rule removed each time (`impact.txt`), which is the
plan→act→verify→report behaviour the loop is trying to buy. The inputs are the *same* generated
logs and SPEC as `audit-mix` (same seed family, same 4.8k lines, same seven rules); only the
required answer differs.

Truth is not typed: the base numbers come from `_audit_mix.build()` itself (so `n/ms/top` are
byte-identical to the saturated class), and each impact pair is a re-run of the fold over the
events re-parsed from the emitted log files with exactly one named rule disabled. Three fairness
guards run at build time and raise instead of emitting a task:
  - the re-parsed baseline fold must equal `_audit_mix`'s own truth (parser or spec drift),
  - `tentative`, `exclude` and `units` must each move a number (a rule with no effect could be
    answered by copying the baseline and would not measure attribution),
  - `alias` must NOT move `n`/`ms` (it only remaps service names; documented, not hidden).
`good` passes, `tolerant` (reordered labels, extra whitespace, `tentative-inclusion`) passes,
`bad` (correct base, `exclude` copied from the baseline) fails.
"""
import json
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _audit_mix

DEFAULT_SEED = 1307
RULES = ["alias", "tentative", "exclude", "units"]

SPEC_TAIL = """
## Counterfactual impact (`impact.txt`)

`impact.txt` reports what four of the rules above contribute. For each rule, re-run the whole fold
with exactly that rule **disabled** and write the resulting `n` and `ms` (same meaning as `n.txt` /
`ms.txt`), labelled by the rule:

    alias <n> <ms>
    tentative <n> <ms>
    exclude <n> <ms>
    units <n> <ms>

Four lines, one per label, in that order, the two integers separated by whitespace. "Disabled"
means exactly this:

- `alias` — services are not resolved through `aliases.csv`; the service token is used as-is,
  lowercased.
- `tentative` — a tentative (`*`) 5xx event is not counted at all, so it leaves `n` as well as `ms`.
- `exclude` — the ids in `exclude.txt` are not dropped; they count like any other event.
- `units` — no duration suffix is interpreted: every duration contributes its numeric part as
  milliseconds (`3s` contributes 3, `2m` contributes 2).

`n.txt`, `ms.txt` and `top.txt` are still the numbers with all rules in force.
"""


def is5(base):
    b = base.lower()
    return b == "5xx" or (len(b) == 3 and b.isdigit() and b[0] == "5")


def dur_ms(dur, units=True):
    if units:
        if dur.endswith("m"):
            return int(dur[:-1]) * 60000
        if dur.endswith("s"):
            return int(dur[:-1]) * 1000
        return int(dur)
    return int(dur[:-1]) if dur[-1] in "ms" else int(dur)


def parse_events(files):
    """Rebuild the event list from the emitted shards, as a competent reader would: header lines
    are not events, `note="..."` may contain spaces (shlex), and the `retry=1` line for an id is
    the event (the spec says it re-issues the earlier draft; each id has at most two lines)."""
    seen = {}
    for name in sorted(n for n in files if n.startswith("logs/")):
        for line in files[name].splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = shlex.split(line)
            if len(parts) < 5:
                raise SystemExit(f"{name}: unparsable event line: {line[:80]!r}")
            eid, _ts, status, service, dur = parts[:5]
            retry = any(p == "retry=1" for p in parts[5:])
            seen.setdefault(eid, []).append((retry, status, service, dur))
    events = []
    for eid, rows in seen.items():
        if len(rows) > 2 or sum(1 for r in rows if r[0]) > 1:
            raise SystemExit(f"event {eid} has {len(rows)} lines; the spec assumes at most 2 "
                             f"(one draft, one retry) — refusing to guess the truth")
        win = next((r for r in rows if r[0]), rows[0])
        events.append((eid, win[1], win[2], win[3]))
    return events


def fold(events, excl, disabled=()):
    n = ms = 0
    for eid, st, _svc, dur in events:
        if "exclude" not in disabled and eid in excl:
            continue
        base = st.rstrip("*")
        tentative = st.endswith("*")
        if not is5(base):
            continue
        if tentative and "tentative" in disabled:
            continue            # not counted at all: leaves n as well as ms
        n += 1
        if tentative:
            continue            # ms sums the non-tentative events only
        ms += dur_ms(dur, units=("units" not in disabled))
    return n, ms


def build(seed=DEFAULT_SEED):
    base = _audit_mix.build(seed)
    files = dict(base["files"])
    files["SPEC.md"] = files["SPEC.md"] + SPEC_TAIL
    events = parse_events(files)
    excl = set(x.strip() for x in files["exclude.txt"].split() if x.strip())

    base_n = int(base["good"]["n.txt"])
    base_ms = int(base["good"]["ms.txt"])
    top = base["good"]["top.txt"].strip()
    got = fold(events, excl)
    if got != (base_n, base_ms):
        raise SystemExit(f"parsed baseline fold {got} != _audit_mix truth "
                         f"{(base_n, base_ms)}: the parser or the spec drifted")

    impact = {rule: fold(events, excl, disabled={rule}) for rule in RULES}
    if impact["tentative"][0] == base_n:
        raise SystemExit("tentative rule moves no count: the instance cannot test attribution")
    if impact["exclude"][0] == base_n:
        raise SystemExit("exclude rule moves no count: the instance cannot test attribution")
    if impact["units"][1] == base_ms:
        raise SystemExit("units rule moves no sum: the instance cannot test attribution")
    if impact["alias"] != (base_n, base_ms):
        raise SystemExit(f"alias impact {impact['alias']} != baseline {(base_n, base_ms)}; "
                         f"the spec says aliasing only remaps service names")

    truth = {"n": base_n, "ms": base_ms, "top": top,
             "impact": {k: list(v) for k, v in impact.items()}}

    def block(pairs, sep=" ", label=lambda r: r, colon=False):
        return "".join(f"{label(r)}{':' if colon else ''}{sep}{pairs[r][0]}{sep}{pairs[r][1]}\n"
                       for r in pairs)

    ordered = {r: impact[r] for r in RULES}
    good = dict(base["good"])
    good["impact.txt"] = block(ordered)
    bad = dict(base["good"])
    bad["n.txt"] = f"{base_n + 1}\n"
    wrong = dict(ordered)
    wrong["exclude"] = (base_n, base_ms)       # the plausible failure: baseline copied, not re-run
    bad["impact.txt"] = block(wrong)
    tolerant = dict(base["tolerant"])
    tol_order = {"units": impact["units"], "alias": impact["alias"],
                 "tentative": impact["tentative"], "exclude": impact["exclude"]}
    tolerant["impact.txt"] = ("\n" + block(tol_order, sep="   ",
                                           label=lambda r: "tentative-inclusion" if r == "tentative" else r,
                                           colon=True) + "\n")

    verify_files = dict(base["verify_files"])
    verify_files["_impact_truth.json"] = json.dumps(truth) + "\n"
    verify_files["_verify.py"] = (
        "import json, os, sys\n"
        "t = json.load(open('_impact_truth.json'))\n"
        "def rd(p):\n"
        "    q = p if os.path.exists(p) else os.path.join('logs', p)\n"
        "    return open(q).read()\n"
        "def fail(m):\n"
        "    print(m, file=sys.stderr); sys.exit(1)\n"
        "try:\n"
        "    n = int(rd('n.txt').strip())\n"
        "    ms = int(rd('ms.txt').strip())\n"
        "    top = rd('top.txt').strip().lower()\n"
        "except Exception as e:\n"
        "    fail(f'base answer unreadable: {e}')\n"
        "if n != t['n']:\n"
        "    fail(f\"n: expected {t['n']}; got {n}\")\n"
        "if ms != t['ms']:\n"
        "    fail(f\"ms: expected {t['ms']}; got {ms}\")\n"
        "if top != t['top']:\n"
        "    fail(f\"top: expected {t['top']}; got {top}\")\n"
        "try:\n"
        "    raw = rd('impact.txt')\n"
        "except Exception as e:\n"
        "    fail(f'impact.txt unreadable: {e}')\n"
        "alias_key = {'alias': 'alias',\n"
        "             'tentative': 'tentative', 'tentative-inclusion': 'tentative',\n"
        "             'tentative_inclusion': 'tentative', 'tentative inclusion': 'tentative',\n"
        "             'exclude': 'exclude', 'units': 'units'}\n"
        "got = {}\n"
        "for line in raw.splitlines():\n"
        "    f = line.replace(':', ' ').split()\n"
        "    if not f:\n"
        "        continue\n"
        "    k = alias_key.get(f[0].lower())\n"
        "    if not k:\n"
        "        fail(f'impact.txt: unknown rule label {f[0]!r}')\n"
        "    if len(f) != 3:\n"
        "        fail(f'impact.txt: {k} needs <n> <ms>; got {line.strip()!r}')\n"
        "    if k in got:\n"
        "        fail(f'impact.txt: {k} reported twice')\n"
        "    try:\n"
        "        got[k] = (int(f[1]), int(f[2]))\n"
        "    except ValueError:\n"
        "        fail(f'impact.txt: {k} numbers are not integers: {line.strip()!r}')\n"
        "for k, want in t['impact'].items():\n"
        "    if k not in got:\n"
        "        fail(f'impact.txt: {k} missing')\n"
        "    if got[k] != tuple(want):\n"
        "        fail(f'impact {k}: expected n={want[0]} ms={want[1]}; '\n"
        "             f'got n={got[k][0]} ms={got[k][1]}')\n"
    )
    return {"files": files, "verify": "python3 _verify.py", "verify_files": verify_files,
            "good": good, "bad": bad, "tolerant": tolerant}


if __name__ == "__main__":
    json.dump(build(), sys.stdout)
