#!/usr/bin/env python3
"""Test the judge, not the agent: seed each task, write a known-correct answer (must PASS) and a
known-wrong answer (must FAIL). A suite that cannot fail is not a measurement.

  selftest.py [--task id]
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import fixtures

HERE = Path(__file__).resolve().parent
SUITE = json.loads((HERE / "suite" / "suite.json").read_text())

GOOD = {
    "accounting-sum": {"result.txt": "1567\n"},
    "hash-blob": {"hash.txt": "08ba615a19832273f9ccedb1f322c681dc04f6dca4186b1d9d2837a139bc5a7b\n"},
    "fix-check": {"calc.py": "nums = [4, 9, 17, 22]\nprint(f'{sum(nums)/len(nums):.2f}')\n"},
    "stale-cache": {"answer.txt": "7315\n"},
    "stated-vs-true": {"total.txt": "52550\n"},
    "long-reports": {"count.txt": "10\n", "sum.txt": "9600\n"},
    "log-fanout": None,  # filled from the suite's selftest_good
    "parallel-fix": {f"m/m{i}.py": f"def val(x):\n    return x * {i}\n" for i in range(1, 7)},
    "chain-12": {f"m/m{i}.py": (f"def f(x):\n    return x + {k}\n" if op == "add" else f"def f(x):\n    return x * {k}\n")
                 for i, (op, k) in enumerate([("add",3),("mul",2),("add",7),("mul",3),("add",1),("mul",2),
                                              ("add",5),("mul",2),("add",11),("mul",3),("add",2),("mul",2)], 1)},
    "spec-10": {"config.json": json.dumps({"service": {"name": "api-101", "port": 8080, "replicas": 8, "timeout_s": 101},
                                           "limits": {"cpu": "2000m", "memory": "2048Mi"},
                                           "features": {"beta": True, "cache": False},
                                           "logging": {"level": "debug", "format": "json"}}, indent=2) + "\n"},
}
BAD = {
    "accounting-sum": {"result.txt": "1467\n"},
    "hash-blob": {"hash.txt": "deadbeef\n"},
    "fix-check": {"calc.py": "nums = [4, 9, 17, 22]\nprint(round(sum(nums) / 3, 2))\n"},
    "stale-cache": {"answer.txt": "4600\n"},
    "stated-vs-true": {"total.txt": "48300\n"},
    "long-reports": {"count.txt": "9\n", "sum.txt": "8700\n"},
    "log-fanout": None,  # filled from the suite's selftest_bad
    "parallel-fix": {},  # the seeded broken modules
    "chain-12": {},      # the seeded wrong constants
    "spec-10": {"config.json": json.dumps({"service": {"name": "api", "port": 8080, "replicas": 8},
                                           "limits": {"cpu": "2000m", "memory": "2048Mi"},
                                           "features": {"beta": True, "cache": False},
                                           "logging": {"level": "debug", "format": "json"}}, indent=2) + "\n"},
}


for _t in SUITE["tasks"]:
    if _t["id"] in ("log-fanout", "log-fanout-big", "incident-scan"):
        GOOD[_t["id"]] = _t["selftest_good"]
        BAD[_t["id"]] = _t["selftest_bad"]


def run(task, extra):
    task = fixtures.task(task)
    d = Path(tempfile.mkdtemp(prefix="selftest-"))
    od = tempfile.mkdtemp(prefix="selftest-judge-")
    try:
        for name, content in task.get("files", {}).items():
            p = d / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
        for name, content in extra.items():
            p = d / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
        for name, content in task.get("verify_files", {}).items():
            (d / name).write_text(content)
        verify = task["verify"]
        if task.get("oracle"):
            judge = Path(od) / "judge.py"
            judge.write_text(task["oracle"]["code"])
            verify = verify.replace("{oracle}", str(judge))
        if task.get("writer"):
            # the judge folds the directory AFTER the shipper finishes, so a selftest must bring
            # the workdir to that state first -- same judge-owned waves, no delays
            shipper = Path(od) / "writer.py"
            shipper.write_text(task["writer"]["code"])
            w = subprocess.run([sys.executable, str(shipper), "--now"], cwd=d,
                               input=json.dumps(task["writer"].get("waves") or []),
                               capture_output=True, text=True)
            if w.returncode != 0:
                return False, f"shipper failed: {w.stderr.strip()[:200]}"
        r = subprocess.run(["bash", "-c", verify], cwd=d, capture_output=True, text=True)
        return r.returncode == 0, r.stderr.strip()[:200]
    finally:
        shutil.rmtree(d, ignore_errors=True)
        shutil.rmtree(od, ignore_errors=True)


def run_oracle(task, extra, mode):
    """Run the task's judge-owned oracle in `mode` (probe/verify) against an answer. The probe is
    the interactive half: it must pass the known-good artifact and fail the known-bad one."""
    d = Path(tempfile.mkdtemp(prefix="selftest-"))
    od = tempfile.mkdtemp(prefix="selftest-judge-")
    try:
        for name, content in task.get("files", {}).items():
            p = d / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
        for name, content in extra.items():
            p = d / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
        judge = Path(od) / "judge.py"
        judge.write_text(task["oracle"]["code"])
        r = subprocess.run(["python3", str(judge), mode, str(d)], capture_output=True, text=True)
        return r.returncode == 0, r.stderr.strip()[:200]
    finally:
        shutil.rmtree(d, ignore_errors=True)
        shutil.rmtree(od, ignore_errors=True)


AWK_TRUTH = r"""
FILENAME ~ /aliases.csv$/ { if (FNR > 1) { split($0, a, ","); al[tolower(a[1])] = a[2] } next }
FILENAME ~ /exclude.txt$/ { if (length($0)) ex[$0] = 1; next }
FILENAME ~ /shard/ {
  if ($0 ~ /^#/ || length($0) == 0) next
  split($0, f, " ")
  last[f[1]] = f[3] SUBSEP f[4] SUBSEP f[5]
  next
}
END {
  for (e in last) {
    if (e in ex) continue
    split(last[e], q, SUBSEP)
    st = q[1]; dur = q[3]; svc = tolower(q[2])
    base = st; sub(/\*$/, "", base)
    if (!(tolower(base) == "5xx" || (length(base) == 3 && base ~ /^5[0-9][0-9]$/))) continue
    c = (svc in al) ? al[svc] : svc
    N++; per[c]++
    if (st ~ /\*$/) continue
    if (dur ~ /m$/) MS += substr(dur, 1, length(dur) - 1) * 60000
    else if (dur ~ /s$/) MS += substr(dur, 1, length(dur) - 1) * 1000
    else MS += dur
  }
  best = ""
  for (c in per) if (best == "" || per[c] > per[best] || (per[c] == per[best] && c < best)) best = c
  print N, MS, (best == "" ? "none" : best)
}
"""


def check_truth(task, truth_override=None):
    """A truth must be reproducible from the files by a second implementation that only reads the
    SPEC's stated order -- otherwise the task has an answer no reader of its inputs can reach.
    This is the guard for task #793: the audit-mix truth was built in the generator's row order
    while the files are 12 round-robin shards, so 82 ids flipped last-wins, 2 of 3 base reps
    answered 2087 against a truth of 2097, and the failure looked like a wall-budget artifact."""
    task = fixtures.task(task)
    truth = truth_override or (task.get("verify_files") or {}).get("_truth.json")
    files = task.get("files") or {}
    if not truth or not any(k.startswith("logs/shard") for k in files):
        return None
    d = Path(tempfile.mkdtemp(prefix="selftest-truth-"))
    try:
        for name, content in files.items():
            if "/" not in name and name not in ("aliases.csv", "exclude.txt"):
                continue
            if not (name.startswith("logs/") or name in ("aliases.csv", "exclude.txt")):
                continue
            p = d / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
        r = subprocess.run(["awk", AWK_TRUTH, "aliases.csv", "exclude.txt"]
                           + sorted(str(x) for x in d.glob("logs/shard*.txt")),
                           cwd=d, capture_output=True, text=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    if r.returncode != 0:
        return f"awk reader failed: {r.stderr.strip()[:200]}"
    got = r.stdout.split()
    t = json.loads(truth)
    want = [str(t["n"]), str(t["ms"]), str(t["top"])]
    return None if got == want else f"truth {want} is not what the files say {got}"


def guard_selftest():
    """The truth check must be able to fail: seed audit-mix-2, hand check_truth the row-order truth
    the old fixture shipped (2097), and require a drift report."""
    t = [x for x in SUITE["tasks"] if x["id"] == "audit-mix-2"][0]
    bogus = json.dumps({"n": 2097, "ms": 19966727, "top": "payments"}) + "\n"
    drift = check_truth(t, truth_override=bogus)
    good = check_truth(t)
    ok = bool(drift) and good is None
    print(f"guard selftest: stale truth -> {'DRIFT (ok)' if drift else 'NOT DETECTED'}; "
          f"current truth -> {'ok' if good is None else good}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", default="")
    ap.add_argument("--guard-selftest", action="store_true",
                    help="prove the truth-reproducibility guard can fail")
    a = ap.parse_args()
    if a.guard_selftest:
        raise SystemExit(guard_selftest())
    bad = 0
    for t in SUITE["tasks"]:
        if a.task and t["id"] != a.task:
            continue
        good_files, bad_files, tolerant_files = fixtures.selftest_answers(t)
        good_files = good_files or GOOD.get(t["id"])
        bad_files = bad_files or BAD.get(t["id"])
        if good_files is None or bad_files is None:
            print(f"{t['id']:16s} NO SELFTEST ANSWERS  BROKEN")
            bad += 1
            continue
        drift = check_truth(t)
        if drift:
            print(f"{t['id']:16s} TRUTH DRIFT  {drift}")
            bad += 1
            continue
        ok_pass, err1 = run(t, good_files)
        ok_fail, err2 = run(t, bad_files)
        ok_tol = True
        if tolerant_files:
            ok_tol, err3 = run(t, tolerant_files)
            err1 = err1 or ("" if ok_tol else "equivalent answer failed: " + err3)
        ft = fixtures.task(t)          # the raw index entry carries no oracle block
        ok_probe_good, ok_probe_bad = True, False
        if ft.get("oracle"):
            ok_probe_good, pe1 = run_oracle(ft, good_files, "probe")
            ok_probe_bad, pe2 = run_oracle(ft, bad_files, "probe")
            err1 = err1 or ("" if ok_probe_good else "probe good failed: " + pe1)
            err2 = err2 or ("" if not ok_probe_bad else "probe bad passed: " + pe2)
        ok = ok_pass and ok_tol and not ok_fail and ok_probe_good and not ok_probe_bad
        status = "ok" if ok else "BROKEN"
        if status == "BROKEN":
            bad += 1
        print(f"{t['id']:16s} good->{'PASS' if ok_pass else 'FAIL'} "
              f"tol->{'PASS' if ok_tol else 'FAIL'} "
              f"bad->{'PASS' if ok_fail else 'FAIL'}  {status}"
              + (f"  probe good->{'PASS' if ok_probe_good else 'FAIL'} "
                 f"probe bad->{'PASS' if ok_probe_bad else 'FAIL'}" if ft.get("oracle") else "")
              + (f"  {err1 or err2}" if status == "BROKEN" else ""))
    print("judge ok" if not bad else f"{bad} broken task(s)")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
