#!/usr/bin/env python3
"""oracle-fold — interactive/adversarial oracle class (cycle 19, agenda #397, #456).

Why this class: every fully specified, single-turn deterministic class saturated at base 1.0
(cycles 10, 11, 12, 15, 16, 17, 18). The one axis never measured is *the input changing under
the arm after it acts*: the arm writes a script, a deterministic oracle runs it on cases it has
not seen, and a failing case is fed back for one revision. Nothing about the judge is stochastic —
the oracle is code, its expected values come from its own reference implementation, and the
final verifier runs every case.

Shape: the arm writes `summarize.py` per SPEC.md (logical-request accounting over a small CSV:
retry folding, 5xx range, nearest-rank p95). The oracle
  - probe  : runs the script on three cases, one at a time, stops at the first failure and prints
             the failing input plus expected/got (this is the feedback the arm gets);
  - verify : runs all eight cases, including five held back from the probe.
Pass therefore requires surviving the oracle's *next* probe, not memorising the one it saw: a
script keyed to the probe texts fails the held-out cases.

Fairness guards run at build time: the reference implementation must pass every case, the
known-bad answer must fail at least one, and the probe set must be a strict subset of verify.
"""
import json
import math
import sys

SPEC = """# summarize.py

`events.csv` is an RFC 4180 CSV (quoted fields may contain commas or newlines; CRLF and blank
lines occur) with the header `ts,service,status,ms,retry_of`. Every non-blank row is one request
attempt. `retry_of` is empty for a first attempt, or the `ts` of the first attempt it retries; an
input contains at most one retry per request. `status` and `ms` are integers.

Write `summarize.py` so that

    python3 summarize.py <path-to-csv>

prints one JSON object with exactly these keys:

- `n` — number of logical requests (a first attempt plus its retry, if any, is one request).
- `errors` — logical requests whose final status is a 5xx: 500 through 599 inclusive. A request
  that first failed and then succeeded on retry is not an error; one that first succeeded and
  then failed on retry is.
- `p95_ms` — nearest-rank 95th percentile of each logical request's total latency in ms, where a
  retried request's total is the sum of both attempts. Nearest rank means: sort the totals
  ascending and take the value at position `ceil(0.95 * n)` (1-based). With `n = 0`, `p95_ms` is
  0. Do not interpolate.

The judge runs the script on additional CSV files of exactly this format, not just the sample.
"""

REF_SRC = '''import csv, io, json, math, sys

def summarize(text):
    rows = [r for r in csv.DictReader(io.StringIO(text, newline=""))
            if (r.get("ts") or "").strip()]
    first = [r for r in rows if not (r.get("retry_of") or "").strip()]
    retries = {(r.get("retry_of") or "").strip(): r
               for r in rows if (r.get("retry_of") or "").strip()}
    totals, errors = [], 0
    for r in first:
        ms, status = int(r["ms"]), int(r["status"])
        rr = retries.get(r["ts"].strip())
        if rr is not None:
            ms += int(rr["ms"])
            status = int(rr["status"])
        totals.append(ms)
        if 500 <= status <= 599:
            errors += 1
    n = len(first)
    totals.sort()
    return {"n": n, "errors": errors,
            "p95_ms": 0 if n == 0 else totals[math.ceil(0.95 * n) - 1]}

if __name__ == "__main__":
    print(json.dumps(summarize(open(sys.argv[1], newline="").read())))
'''

BAD_SRC = '''import csv, io, json, sys

rows = [r for r in csv.DictReader(io.StringIO(open(sys.argv[1], newline="").read()))
        if (r.get("ts") or "").strip()]
totals, errors = [], 0
for r in rows:                      # every attempt counted as its own request
    totals.append(int(r["ms"]))
    if 500 <= int(r["status"]) <= 599:
        errors += 1
totals.sort()
n = len(totals)
p95 = 0 if not n else round(totals[max(0, int(0.95 * n) - 1)] + 0.05 * (totals[-1] - totals[max(0, int(0.95 * n) - 1)]))
print(json.dumps({"n": n, "errors": errors, "p95_ms": p95}))
'''

# The probe set is what a failing arm is shown, one case at a time. Cases after it are held out
# until the final verifier: a script that special-cases the probe texts cannot pass.
CASES = [
    ("base", """ts,service,status,ms,retry_of
100,api,200,10,
101,api,200,20,
102,web,500,30,
103,web,200,40,
104,api,599,50,
"""),
    ("quoted", """ts,service,status,ms,retry_of
1,"api, us-east",200,12,
2,"api, us-east",503,8,
3,web,200,100,
"""),
    ("retry", """ts,service,status,ms,retry_of
10,api,500,30,
11,api,200,20,10
12,web,200,5,
"""),
    ("5xx-boundary", """ts,service,status,ms,retry_of
1,a,499,1,
2,a,500,2,
3,a,599,3,
4,a,600,4,
"""),
    ("crlf-blank", "ts,service,status,ms,retry_of\r\n1,a,200,7,\r\n\r\n2,b,503,9,\r\n"),
    ("single", """ts,service,status,ms,retry_of
1,only,200,42,
"""),
    ("empty", """ts,service,status,ms,retry_of
"""),
    ("twenty", "ts,service,status,ms,retry_of\n"
               + "".join(f"{i},svc,200,{i},\n" for i in range(1, 21))),
    ("embedded-newline", 'ts,service,status,ms,retry_of\n1,"api, west\\nzone",200,5,\n'),
]
PROBE = [c[0] for c in CASES[:3]]

ORACLE = r'''#!/usr/bin/env python3
"""Deterministic oracle for oracle-fold. Usage: judge.py probe|verify <workdir>.
Expected values are computed by the reference implementation, never typed."""
import csv, io, json, math, os, subprocess, sys, tempfile
from pathlib import Path

REF_SRC = __REF_SRC__
CASES = __CASES__
PROBE = __PROBE__

def summarize(text):
    rows = [r for r in csv.DictReader(io.StringIO(text, newline=""))
            if (r.get("ts") or "").strip()]
    first = [r for r in rows if not (r.get("retry_of") or "").strip()]
    retries = {(r.get("retry_of") or "").strip(): r
               for r in rows if (r.get("retry_of") or "").strip()}
    totals, errors = [], 0
    for r in first:
        ms, status = int(r["ms"]), int(r["status"])
        rr = retries.get(r["ts"].strip())
        if rr is not None:
            ms += int(rr["ms"])
            status = int(rr["status"])
        totals.append(ms)
        if 500 <= status <= 599:
            errors += 1
    n = len(first)
    totals.sort()
    return {"n": n, "errors": errors,
            "p95_ms": 0 if n == 0 else totals[math.ceil(0.95 * n) - 1]}

def run_case(workdir, name, text):
    want = summarize(text)
    fd, path = tempfile.mkstemp(prefix="case-", suffix=".csv")
    try:
        with os.fdopen(fd, "w", newline="") as fh:
            fh.write(text)
        p = subprocess.run([sys.executable, "summarize.py", path], cwd=workdir,
                           capture_output=True, text=True, timeout=30)
    finally:
        os.unlink(path)
    if p.returncode != 0:
        return want, None, (p.stderr or p.stdout).strip()[-300:]
    try:
        return want, json.loads(p.stdout.strip()), None
    except Exception as e:
        return want, None, f"stdout is not JSON: {e}: {p.stdout.strip()[:120]}"

def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("probe", "verify"):
        sys.exit("usage: judge.py probe|verify <workdir>")
    mode, workdir = sys.argv[1], sys.argv[2]
    names = PROBE if mode == "probe" else [c[0] for c in CASES]
    bad = 0
    for name, text in CASES:
        if name not in names:
            continue
        want, got, err = run_case(workdir, name, text)
        if got == want:
            continue
        bad += 1
        print(f"case {name!r} failed", file=sys.stderr)
        print(f"input:\n{text}", file=sys.stderr)
        print(f"expected: {json.dumps(want, sort_keys=True)}", file=sys.stderr)
        print(f"got: {err or json.dumps(got, sort_keys=True)}", file=sys.stderr)
        if mode == "probe":
            break
    if bad:
        print(f"{mode}: {bad} failing case(s)", file=sys.stderr)
        sys.exit(1)
    print(f"{mode}: all cases pass")

main()
'''

VERIFY = "python3 {oracle} verify ."


def build():
    ns = {}
    exec(REF_SRC, ns)
    ref = ns["summarize"]
    # fairness guards: the reference passes every case, and the known-bad answer fails at least one
    for name, text in CASES:
        ref(text)
    bad_ns = {}
    # BAD_SRC is a script, not an importable module; run it against each case rather than exec it.
    import subprocess
    import tempfile
    fails = 0
    for name, text in CASES:
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as fh:
            fh.write(text)
            path = fh.name
        try:
            p = subprocess.run([sys.executable, "-c", BAD_SRC.replace(
                "sys.argv[1]", repr(path))], capture_output=True, text=True)
            try:
                got = json.loads(p.stdout.strip())
            except Exception:
                got = None
            if got != ref(text):
                fails += 1
        finally:
            import os
            os.unlink(path)
    if fails == 0:
        raise SystemExit("oracle-fold: known-bad answer passes every case — judge is broken")
    if not set(PROBE) < {c[0] for c in CASES}:
        raise SystemExit("oracle-fold: probe set must be a strict subset of the verify cases")
    code = ORACLE.replace("__REF_SRC__", repr(REF_SRC)) \
                 .replace("__CASES__", repr(CASES)).replace("__PROBE__", repr(PROBE))
    return {
        "files": {"SPEC.md": SPEC},
        "good": {"summarize.py": REF_SRC},
        "bad": {"summarize.py": BAD_SRC},
        "oracle": {"cmd": "python3 {oracle} probe .", "code": code, "max_turns": 2,
                   "timeout_s": 60},
        "verify": VERIFY,
    }


if __name__ == "__main__":
    json.dump(build(), sys.stdout)
