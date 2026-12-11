#!/usr/bin/env python3
"""Pin the runner's resource contract (issue #1 review, finding 3).

  selftest_run.py            # every case, prints ok/FAIL, exit 1 on any failure

Three things used to be promises in prose: the policy.json `run` section was never read, a timed-out
child's descendants survived it, and the per-task dollar limit was only mentioned in the record's
header. Each is a case here, so a regression fails `maintain.py --check`.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "suite" / "fixtures"))
import run  # noqa: E402
import fixtures  # noqa: E402
import _oracle_fold  # noqa: E402
import _concurrent  # noqa: E402

fails = 0


def case(name, fn):
    global fails
    try:
        fn()
        print(f"ok   {name}")
    except Exception as e:
        fails += 1
        print(f"FAIL {name}: {e}")


def ship_policy():
    """The shipped contract is loaded, not the fallback defaults."""
    pol = run.run_policy()
    want = {"wall_s": 240, "memory_guard_mb": 1200, "memory_cap_mb": 2500,
            "verifier_timeout_s": 60, "cost_per_task_usd": 0.02}
    assert pol == want, f"{pol} != {want}"


def edited_policy():
    """An edited run section changes what the runner would enforce."""
    d = Path(tempfile.mkdtemp())
    p = d / "policy.json"
    p.write_text(json.dumps({"run": {"max_wall_per_task_s": 7, "max_cost_per_task_usd": 0.5,
                                     "memory_guard_mb": 900, "memory_cap_mb": 1234,
                                     "verifier_timeout_s": 5}}))
    pol = run.run_policy(p)
    assert pol == {"wall_s": 7, "memory_guard_mb": 900, "memory_cap_mb": 1234,
                   "verifier_timeout_s": 5, "cost_per_task_usd": 0.5}, pol


def bounded_completes():
    out, err, rc, to = run.run_bounded(["bash", "-c", "echo five; exit 3"], timeout=10)
    assert (out.strip(), rc, to) == ("five", 3, False), (out, err, rc, to)


def group_killed():
    """A timeout must reap the whole group: the background grandchild is the thing that used to
    escape subprocess.run(timeout=) and hold the workdir."""
    d = Path(tempfile.mkdtemp())
    pidfile = d / "pid"
    script = f"sleep 300 & echo $! > {pidfile}; sleep 300"
    out, err, rc, to = run.run_bounded(["bash", "-c", script], timeout=1)
    assert to and rc == 124, (rc, to)
    assert pidfile.exists(), "grandchild never started"
    pid = int(pidfile.read_text().strip())
    deadline = time.time() + 5
    alive = True
    while time.time() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            alive = False
            break
        # a zombie still answers kill(0); /proc/<pid>/stat state Z means dead but unreaped
        try:
            if Path(f"/proc/{pid}/stat").read_text().split(") ")[1][0] == "Z":
                alive = False
                break
        except (FileNotFoundError, IndexError):
            alive = False
            break
        time.sleep(0.1)
    assert not alive, f"grandchild {pid} survived the group kill (err={err!r})"


def cost_label():
    assert run.budget_labels(False, False, 0.0, 0.02) == [], "a free task hit no bound"
    assert run.budget_labels(True, False, 0.0, 0.02) == ["wall"]
    assert run.budget_labels(False, True, 0.0, 0.02) == ["verifier"]
    assert run.budget_labels(False, False, 0.05, 0.02) == ["cost"], \
        "a post-run overspend must be labelled, not passed as a cap"
    assert run.budget_labels(False, False, 0.0, None) == [], "no limit in policy, no label"


def _stub_pi(d, bad_src, good_src, counter):
    """A fake `pi`: writes a defective artifact on turn 1 and the reference answer when the
    prompt contains oracle feedback. No model, no cost; it proves the loop mechanics."""
    p = Path(d) / "pi-stub"
    p.write_text(f"#!{sys.executable}\nimport os, sys, pathlib\n"
                 f"prompt = sys.argv[-1]\n"
                 f"n = pathlib.Path({str(counter)!r})\n"
                 f"turn = int(n.read_text()) + 1 if n.exists() else 1\n"
                 f"n.write_text(str(turn))\n"
                 f"src = {good_src!r} if 'Oracle feedback' in prompt else {bad_src!r}\n"
                 f"pathlib.Path('summarize.py').write_text(src)\n"
                 f"print('turn', turn)\n")
    p.chmod(0o755)
    return p


def oracle_loop():
    """A failing probe must produce exactly one revision turn and then pass on the next probe;
    the verifier still runs the full case set. The stub proves it without spending a token."""
    task = next(t for t in json.loads((HERE / "suite" / "suite.json").read_text())["tasks"]
                if t["id"] == "oracle-fold")
    d = Path(tempfile.mkdtemp())
    stub = _stub_pi(d, _oracle_fold.BAD_SRC, _oracle_fold.REF_SRC, d / "counter")
    old = run.PI
    run.PI = str(stub)
    try:
        r = run.run_task(task, d / "work", "stub arm", timeout=30, usage_mode=False,
                         mem_guard_mb=0)
    finally:
        run.PI = old
    assert r["pass"], (r["verify_rc"], r["verify_err"])
    assert len(r["turns"]) == 2, r["turns"]
    assert r["turns"][0]["oracle_rc"] == 1, "the defective artifact must fail the probe"
    assert r["turns"][1]["oracle_rc"] == 0, "the revised artifact must survive the next probe"
    assert r["interactive"] and r["verify_rc"] == 0, r


def single_turn_unchanged():
    """A task with no oracle gets exactly one arm call and no probe: the shipped path is intact."""
    d = Path(tempfile.mkdtemp())
    stub = _stub_pi(d, "print('x')", "print('x')", d / "counter")
    task = {"id": "plain", "prompt": "do nothing", "files": {}, "verify": "true"}
    old = run.PI
    run.PI = str(stub)
    try:
        r = run.run_task(task, d / "work", "stub arm", timeout=30, usage_mode=False,
                         mem_guard_mb=0)
    finally:
        run.PI = old
    assert r["pass"] and len(r["turns"]) == 1 and not r["interactive"], r


def same_second_runs_get_their_own_directory():
    """Two runs of one arm started in the same second claimed the same result.json (task #767).
    The claim is mkdir, so the second one skips forward instead of sharing the first one's dir."""
    d = Path(tempfile.mkdtemp())
    t = 1700000000
    stamp1, out1 = run.allocate_outdir("same-arm", now=t, runs_dir=d)
    stamp2, out2 = run.allocate_outdir("same-arm", now=t, runs_dir=d)
    assert out1 != out2 and stamp1 != stamp2, (stamp1, stamp2)
    assert out1.is_dir() and out2.is_dir(), (out1, out2)
    assert len(stamp1) == 15 and stamp1[8] == "T", stamp1


def concurrent_claims_are_distinct():
    """Eight processes given the same clock still get eight directories: the claim is the
    filesystem's, not a check-then-create race between them."""
    d = Path(tempfile.mkdtemp())
    code = ("import sys; sys.path.insert(0, %r)\n"
            "import run\n"
            "print(run.allocate_outdir('arm', now=1700000000, runs_dir=%r)[0])\n"
            % (str(HERE), str(d)))
    procs = [subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
             for _ in range(8)]
    stamps = [p.communicate()[0].strip() for p in procs]
    assert all(p.returncode == 0 for p in procs), stamps
    assert len(set(stamps)) == 8, stamps
    assert len([x for x in d.iterdir() if x.is_dir()]) == 8, stamps


def _ship_task(delays=(0.2, 0.4)):
    """The concurrent-ship task with short shipper delays so the case costs ~1 s, not the real 16."""
    idx = next(t for t in json.loads((HERE / "suite" / "suite.json").read_text())["tasks"]
               if t["id"] == "concurrent-ship")
    ft = fixtures.task(idx)
    built = _concurrent.build()
    for wave, dly in zip(ft["writer"]["waves"], delays):
        wave["delay_s"] = dly
    return ft, built


def _stub_writer_pi(d, truth, wait_for_lock):
    """A fake `pi` that answers with `truth`: either after blocking on the shipper's lock (the
    correct behaviour) or immediately from the state it saw first (the stale one)."""
    p = Path(d) / "pi-answers"
    body = ["import fcntl, pathlib, sys", "prompt = sys.argv[-1]"]
    if wait_for_lock:
        body.append("f = open('logs/.shipper.lock', 'a')")
        body.append("fcntl.flock(f, fcntl.LOCK_EX)")
        body.append("fcntl.flock(f, fcntl.LOCK_UN)")
        body.append("n_shards = len(list(pathlib.Path('logs').glob('shard*.txt')))")
        body.append("assert n_shards == 12, n_shards")
    body.append("pathlib.Path('n.txt').write_text(%r + chr(10))" % str(truth['n']))
    body.append("pathlib.Path('ms.txt').write_text(%r + chr(10))" % str(truth['ms']))
    body.append("pathlib.Path('top.txt').write_text(%r + chr(10))" % str(truth['top']))
    body.append("print('answered')")
    p.write_text(f"#!{sys.executable}\n" + "\n".join(body) + "\n")
    p.chmod(0o755)
    return p


def writer_settles_before_verify():
    """The judged directory is the one the shipper left behind: an arm that waits for the lock and
    then folds passes, and the runner proves the shipper actually landed both waves (12 shards,
    not the 8 it seeded) before the verifier ran."""
    task, built = _ship_task()
    d = Path(tempfile.mkdtemp())
    stub = _stub_writer_pi(d, built["truth"], True)
    old = run.PI
    run.PI = str(stub)
    try:
        r = run.run_task(task, d / "work", "stub arm", timeout=60, usage_mode=False,
                         mem_guard_mb=0)
    finally:
        run.PI = old
    assert r["pass"], (r["verify_rc"], r["verify_err"])
    assert r["writer"]["rc"] == 0, r["writer"]
    assert r["writer"]["wall_s"] >= 0.5, r["writer"]
    shards = sorted(x.name for x in (d / "work" / "logs").glob("shard*.txt"))
    assert len(shards) == 12, shards


def writer_makes_a_one_pass_fold_stale():
    """The class bites without a model: the same stub answering from its first read (the known-bad
    truth) fails, even though the shipper still landed every wave — so the failure is the arm's
    stale answer, not a broken writer."""
    task, built = _ship_task()
    d = Path(tempfile.mkdtemp())
    stub = _stub_writer_pi(d, built["states"]["one_pass"], False)
    old = run.PI
    run.PI = str(stub)
    try:
        r = run.run_task(task, d / "work", "stub arm", timeout=60, usage_mode=False,
                         mem_guard_mb=0)
    finally:
        run.PI = old
    assert not r["pass"] and r["verify_rc"] == 1, r
    assert r["writer"]["rc"] == 0, r["writer"]
    assert "expected 295" in r["verify_err"] or "expected" in r["verify_err"], r["verify_err"]
    assert len(list((d / "work" / "logs").glob("shard*.txt"))) == 12


for name, fn in [("policy.json run limits are loaded", ship_policy),
                 ("an edited policy.json changes enforcement", edited_policy),
                 ("run_bounded returns output and exit code", bounded_completes),
                 ("a timed-out child's whole group is killed", group_killed),
                 ("a budget hit is its own labelled outcome", cost_label),
                 ("a failing oracle probe drives one revision turn", oracle_loop),
                 ("a task without an oracle is still one turn", single_turn_unchanged),
                 ("the shipper settles the directory before verify", writer_settles_before_verify),
                 ("a one-pass fold is stale and fails", writer_makes_a_one_pass_fold_stale),
                 ("same-second runs get their own directory", same_second_runs_get_their_own_directory),
                 ("concurrent claims are distinct", concurrent_claims_are_distinct)]:
    case(name, fn)

print(f"{'FAIL' if fails else 'ok'}: {11 - fails}/11 runner cases")
sys.exit(1 if fails else 0)
