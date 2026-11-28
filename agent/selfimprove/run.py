#!/usr/bin/env python3
"""Run one harness arm over the pinned suite and record the result.

  run.py --arm arms/base.md [--tasks accounting-sum,hash-blob] [--reps 3] [--tag smoke]
         [--timeout 240] [--dry]

Each task gets a fresh directory under runs/<stamp>/<arm>/<task>-r<N>/, seeded with the suite's
files, then `pi --print` runs the prompt there with the arm appended to the system prompt and
every other harness layer disabled (no extensions, skills, context files, templates, MCP), so the
arm is the only variable. The verifier command then decides pass/fail.
"""
import argparse
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import fixtures

HERE = Path(__file__).resolve().parent
SUITE = HERE / "suite" / "suite.json"
LEDGER = HERE / "ledger.jsonl"
RUNS = HERE / "runs"
PI = shutil.which("pi") or "/usr/bin/pi"
AGENT_DIR = Path(os.environ.get("PI_AGENT_DIR", str(Path.home() / ".pi" / "agent")))
SUBAGENT_EXT = AGENT_DIR / "extensions" / "subagent" / "index.ts"
# The invocation is part of the frozen evaluation contract (contract.py), so it lives here once
# and is read, never copied: a flag added inline would otherwise escape the contract hash.
AGENT_FLAGS = ["--no-session", "-ne", "-ns", "-nc", "-np", "--no-mcp"]
DEFAULT_TOOLS = "read,bash,edit,write"


def suite_sha(root=None, suite_path=None):
    """Fingerprint of the judge, not just its index. suite.json names the tasks, but
    suite/fixtures/*.py builds their inputs and verifiers: regenerating a fixture changes what the
    arm is scored on while suite.json stays byte-identical. Hash both, sorted, file name included
    (2026-11-17 review, finding 2 — verified: an edited fixture left suite_sha unchanged).
    A confirmation suite is generated outside suite/, so its own bytes are the index and the
    generators below it are still hashed: the family code is part of the judge."""
    base = Path(root) if root else HERE
    h = hashlib.sha256()
    index = Path(suite_path) if suite_path else base / "suite" / "suite.json"
    files = sorted([index] + list((base / "suite" / "fixtures").glob("*.py")))
    for p in files:
        h.update(p.name.encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_rev(path):
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=5)
        return out.stdout.strip() or None
    except Exception:
        return None


def parse_json_stream(out):
    """Extract the last assistant text, summed usage, and the resolved model identity from
    `pi --mode json` records. The identity is what the provider actually answered with — a
    drifting default model must not be credited to the arm (2026-11-17 review, finding 3)."""
    text, usage = [], {"input": 0, "output": 0, "cost": 0.0, "turns": 0}
    ident = {}
    for line in out.splitlines():
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("type") != "message_end":
            continue
        msg = ev.get("message") or {}
        if msg.get("role") != "assistant":
            continue
        for blk in msg.get("content") or []:
            if blk.get("type") == "text":
                text.append(blk.get("text", ""))
        u = msg.get("usage") or {}
        usage["input"] += u.get("input") or 0
        usage["output"] += u.get("output") or 0
        usage["cost"] += ((u.get("cost") or {}).get("total") or 0)
        usage["turns"] += 1
        if not ident and msg.get("provider"):
            ident = {"model_provider": msg.get("provider"),
                     "model_resolved": msg.get("model"),
                     "model_response": msg.get("responseModel")}
    return "\n".join(t for t in text if t).strip(), usage, ident


def mem_available_mb():
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 10_000


def run_policy(path=None):
    """The declared resource contract, loaded from policy.json's `run` section. The runner used to
    hardcode these (issue #1 review, finding 3); the defaults below are only a fallback for a tree
    with no policy file, and must stay equal to policy.json v3."""
    p = Path(path) if path else HERE / "policy.json"
    pol = json.loads(p.read_text()).get("run", {}) if p.exists() else {}
    return {"wall_s": int(pol.get("max_wall_per_task_s", 240)),
            "memory_guard_mb": int(pol.get("memory_guard_mb", 1200)),
            "memory_cap_mb": int(pol.get("memory_cap_mb", 2500)),
            "verifier_timeout_s": int(pol.get("verifier_timeout_s", 60)),
            "cost_per_task_usd": pol.get("max_cost_per_task_usd")}


def _kill_group(proc):
    """Kill the child AND every descendant. subprocess.run(timeout=) kills only the pid it started:
    pi's bash-tool grandchildren and the verifier's children kept running after the run was recorded
    (issue #1 review, finding 3), holding memory and writing into the workdir."""
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        try:
            proc.kill()
        except Exception:
            pass


def run_bounded(cmd, cwd=None, env=None, timeout=None):
    """Run cmd in its own session under a hard wall bound. Returns (stdout, stderr, rc, timed_out).
    A timed-out child is killed by process group, so nothing it spawned survives the run."""
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         start_new_session=True)
    try:
        out, err = p.communicate(timeout=timeout)
        return out or "", err or "", p.returncode, False
    except subprocess.TimeoutExpired:
        _kill_group(p)
        out, err = p.communicate()
        return out or "", f"{err or ''}\n[killed: wall bound {timeout}s]", 124, True


def budget_labels(timed_out, verifier_timed_out, cost, cost_limit):
    """Which bound a task hit, as its own outcome rather than as a task failure. `cost` is a
    post-run acceptance label (policy note): the run already happened, so it cannot be a cap."""
    labels = []
    if timed_out:
        labels.append("wall")
    if verifier_timed_out:
        labels.append("verifier")
    if cost_limit is not None and (cost or 0) > float(cost_limit):
        labels.append("cost")
    return labels


def answer_sha(files):
    """The public commitment for a held-out task's judge files."""
    return hashlib.sha256(json.dumps(files or {}, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def check_commitment(task, entry):
    """Refuse a sealed entry that does not hash to the commitment frozen before the candidate ran.
    The entry is {verify_files, selftest}; committing to the known-good answer too means a later
    edit to what "correct" means is caught, not just an edit to the judge files."""
    want = task.get("answer_commit")
    got = answer_sha(entry)
    if want and got != want:
        raise SystemExit(f"REFUSE: sealed answers for {task['id']} do not match the frozen "
                         f"answer_commit ({got[:12]} != {want[:12]})")
    return entry


def run_task(task, workdir, arm_text, timeout, subagent=False, usage_mode=False, model=None,
             mem_guard_mb=1200, mem_cap_mb=2500, verify_timeout=60, cost_limit=None, answers=None):
    workdir.mkdir(parents=True, exist_ok=True)
    task = fixtures.task(task)          # expand large generated inputs, judge files, verifier
    for name, content in task.get("files", {}).items():
        (workdir / name).parent.mkdir(parents=True, exist_ok=True)
        (workdir / name).write_text(content)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PI_")}
    tools = DEFAULT_TOOLS
    base_cmd = [PI, *AGENT_FLAGS]
    if subagent:
        # delegation arm: the only enabled extension is the subagent tool + the agents/ roster
        tools += ",subagent"
        base_cmd += ["-e", str(SUBAGENT_EXT)]
    if model:                      # --model local/<gguf> runs the suite offline ($0)
        base_cmd += ["--model", model]
    base_cmd += ["--tools", tools, "--mode", "json" if usage_mode else "text",
                 "--append-system-prompt", arm_text]
    # An interactive task carries a judge-owned oracle program. It is written OUTSIDE the workdir,
    # so the arm can neither read nor edit it between turns; {oracle} in the probe/verify commands
    # is replaced with its path. Without an oracle this is exactly the single-turn runner.
    oracle = task.get("oracle")
    oracle_dir = Path(tempfile.mkdtemp(prefix="oracle-")) if oracle else None
    if oracle:
        judge = oracle_dir / "judge.py"
        judge.write_text(oracle["code"])
        judge.chmod(0o600)
    # A task may also start a judge-owned *shipper* before the arm, which appends to the workdir
    # while the arm works (the held-out/stochastic class, cycle 20). Its waves arrive on stdin, so
    # the shards it has not written yet exist nowhere on the arm's filesystem: the arm can wait for
    # the lock or be stale, but it cannot read ahead. The runner waits for it to exit before the
    # verifier runs, so the verifier folds a settled directory.
    writer = task.get("writer")
    writer_dir = Path(tempfile.mkdtemp(prefix="writer-")) if writer else None
    writer_proc, writer_t0, writer_state = None, 0.0, {}

    def start_writer():
        nonlocal writer_proc, writer_t0
        wpath = writer_dir / "writer.py"
        wpath.write_text(writer["code"])
        wpath.chmod(0o600)
        writer_t0 = time.time()
        p = subprocess.Popen([sys.executable, str(wpath)], cwd=workdir, env=env,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, start_new_session=True)
        p.stdin.write(json.dumps(writer.get("waves") or []))
        p.stdin.close()
        # handshake: start the arm only once the shipper holds the lock, so "the shipper is
        # running" is true on the arm's first look rather than a race it could win by being fast
        ready = workdir / "logs" / ".shipper.pid"
        deadline = time.time() + int(writer.get("ready_timeout_s", 15))
        while time.time() < deadline and p.poll() is None and not ready.exists():
            time.sleep(0.05)
        writer_proc = p
        return p.poll() is None

    def stop_writer():
        """Wait for the shipper to finish, then reap it. A shipper that never exits is killed by
        group and labelled a budget hit, exactly like any other bounded child."""
        if not writer_proc:
            return
        timed_out = False
        try:
            writer_proc.wait(timeout=int(writer.get("timeout_s", 120)))
        except subprocess.TimeoutExpired:
            _kill_group(writer_proc)
            try:
                writer_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
            timed_out = True
        writer_state.update({"rc": None if timed_out else writer_proc.returncode,
                             "wall_s": round(time.time() - writer_t0, 1),
                             "timed_out": timed_out})
        shutil.rmtree(writer_dir, ignore_errors=True)

    def judge_path(cmd):
        return cmd.replace("{oracle}", str(oracle_dir / "judge.py")) if "{oracle}" in cmd else cmd

    def arm_call(prompt):
        cmd = list(base_cmd) + [prompt]
        # memory guard: a global OOM on this 7.8 GB box killed the X session once (2026-11-14).
        # Refuse to start a run that cannot fit, and cap the child's cgroup when systemd-run exists.
        if mem_available_mb() < mem_guard_mb:
            return None, f"only {mem_available_mb()} MB available (guard {mem_guard_mb} MB)"
        if shutil.which("systemd-run"):
            cmd = ["systemd-run", "--user", "--scope", "--quiet",
                   "-p", f"MemoryMax={mem_cap_mb}M", "-p", "MemorySwapMax=1G", "--"] + cmd
        out, err, rc, timed_out = run_bounded(cmd, cwd=workdir, env=env, timeout=timeout)
        if usage_mode:
            text, use, ident = parse_json_stream(out)
        else:
            text, use, ident = out.strip(), {"input": 0, "output": 0, "cost": 0.0, "turns": 0}, {}
        return {"text": text, "usage": use, "ident": ident, "rc": rc,
                "timed_out": timed_out, "err": err}, None

    max_turns = int((oracle or {}).get("max_turns", 1)) if oracle else 1
    feedback = ""
    turns = []
    if writer:
        start_writer()
    t0 = time.time()
    for turn in range(1, max_turns + 1):
        prompt = task["prompt"] if turn == 1 else (
            task["prompt"] + "\n\n## Oracle feedback (revision turn " + str(turn) + ")\n"
            "A deterministic probe ran your artifact and it failed:\n\n" + feedback[:3000] +
            "\n\nYour files persist in this directory. Re-read the spec and your script, fix the "
            "cause (do not special-case one input), and leave the artifact in place.")
        res, skipped = arm_call(prompt)
        if skipped:
            turns.append({"turn": turn, "skipped": skipped})
            break
        turns.append({"turn": turn, "agent_rc": res["rc"], "timed_out": res["timed_out"],
                      "usage": res["usage"], "ident": res["ident"],
                      "reply": res["text"][:400]})
        if res["timed_out"] or res["rc"] != 0 or not oracle:
            break
        probe_timeout = int(oracle.get("timeout_s", verify_timeout))
        pout, perr, prc, pto = run_bounded(["bash", "-c", judge_path(oracle["cmd"])],
                                          cwd=workdir, timeout=probe_timeout)
        turns[-1]["oracle_rc"] = prc
        turns[-1]["oracle_timed_out"] = pto
        if prc == 0 and not pto:
            break
        feedback = (perr or pout).strip() or f"probe exited {prc}"
    wall = round(time.time() - t0, 1)
    stop_writer()
    last = turns[-1] if turns else {}
    tum = last.get("reply", "")
    tusage = {"input": sum((t.get("usage") or {}).get("input", 0) for t in turns),
              "output": sum((t.get("usage") or {}).get("output", 0) for t in turns),
              "cost": sum((t.get("usage") or {}).get("cost", 0.0) for t in turns),
              "turns": sum((t.get("usage") or {}).get("turns", 0) for t in turns)}
    tident = next((t["ident"] for t in turns if t.get("ident")), {})
    rc = last.get("agent_rc", -1)
    timed_out = any(t.get("timed_out") for t in turns)
    if last.get("skipped"):             # the arm never ran; the verifier says nothing about it
        if oracle_dir:
            shutil.rmtree(oracle_dir, ignore_errors=True)
        return {"id": task["id"], "pass": False, "verify_rc": -1, "writer": writer_state,
                "verify_err": f"skipped: {last['skipped']}", "agent_rc": -1,
                "wall_s": 0.0, "reply": "", "usage": {}, "files": [],
                "turns": turns, "interactive": bool(oracle),
                "budget": ["memory"], "budget_exceeded": True, "timed_out": False,
                "verify_timed_out": False, "cost_over_limit": False}
    # judge-owned verifier files are (re)written AFTER the arm runs, so an arm cannot tamper with them.
    # A confirmation family publishes only answer_commit; the sealed material is revealed here and
    # must hash to the commitment frozen before the candidate ran (contract.py / confirm.py).
    if answers is not None:
        if task["id"] not in answers:
            raise SystemExit(f"REFUSE: sealed answers have no entry for {task['id']}")
        verify_files = check_commitment(task, answers[task["id"]])["verify_files"]
    else:
        verify_files = task.get("verify_files", {})
    for name, content in verify_files.items():
        (workdir / name).parent.mkdir(parents=True, exist_ok=True)
        (workdir / name).write_text(content)
    # A verifier is a subprocess like any other: it gets a bound and the same group kill, and a
    # hung one is a budget outcome, not a task failure (it tells us nothing about the arm).
    _, verr, vrc, vto = run_bounded(["bash", "-c", judge_path(task["verify"])], cwd=workdir,
                                    timeout=verify_timeout)
    verr = verr.strip()
    timed_out = timed_out or rc == 124   # pi's own wall guard exits 124 too
    if oracle_dir:
        shutil.rmtree(oracle_dir, ignore_errors=True)
    cost = float((tusage or {}).get("cost") or 0.0)
    if writer_state.get("timed_out"):
        vto = True                 # a hung shipper invalidates the judged state, not the arm
    labels = budget_labels(timed_out, vto, cost, cost_limit)
    return {
        "id": task["id"],
        "writer": writer_state,
        "pass": vrc == 0 and not timed_out,
        "verify_rc": vrc,
        "verify_err": verr[:300],
        "agent_rc": rc,
        "wall_s": wall,
        "reply": tum[:400],
        "usage": tusage,
        "model_ident": tident,
        "turns": turns,
        "interactive": bool(oracle),
        "timed_out": timed_out,
        "verify_timed_out": vto,
        "cost_usd": round(cost, 6),
        "cost_over_limit": "cost" in labels,
        "budget": labels,
        # a run that hit wall/verifier/memory did not finish; a cost overrun happened after the
        # fact and is a separate post-run label, so the two must not share a flag
        "budget_exceeded": any(l in ("wall", "verifier") for l in labels),
        "files": sorted(p.name for p in workdir.iterdir()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--tasks", default="")
    ap.add_argument("--suite", default="",
                    help="suite JSON to score (default suite/suite.json); a confirmation family "
                         "lives outside suite/ and is bound by --variant-seed + --confirm-sha")
    ap.add_argument("--variant-seed", default="",
                    help="confirmation seed from the freeze manifest (provenance, never a verdict)")
    ap.add_argument("--confirm-sha", default="",
                    help="confirm.py manifest sha this run belongs to")
    ap.add_argument("--answers", default="",
                    help="sealed answers JSON for a held-out family; revealed after the arm run and "
                         "checked against each task's answer_commit (default: inline verify_files)")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--tag", default="")
    ap.add_argument("--parent", default="",
                    help="arm name or run stamp this candidate descends from (lineage)")
    ap.add_argument("--timeout", type=int, default=None,
                    help="wall bound per task; default is policy.json run.max_wall_per_task_s")
    ap.add_argument("--subagent", action="store_true",
                    help="enable the subagent tool + agents/ roster (delegation arms)")
    ap.add_argument("--usage", action="store_true", default=True,
                    help="capture token/cost usage via --mode json (default on)")
    ap.add_argument("--no-usage", dest="usage", action="store_false")
    ap.add_argument("--model", default="",
                    help="model pattern passed to pi (e.g. local/qwen2.5-1.5b-instruct-q4_k_m) "
                         "— a loopback model makes a run cost $0; default = pi's own default")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    # The declared resource contract lives in policy.json; the runner used to hardcode it.
    pol = run_policy()
    if a.timeout is None:
        a.timeout = pol["wall_s"]
    mem_guard_mb, mem_cap_mb = pol["memory_guard_mb"], pol["memory_cap_mb"]
    verify_timeout, cost_limit = pol["verifier_timeout_s"], pol["cost_per_task_usd"]

    suite_path = Path(a.suite).resolve() if a.suite else SUITE
    suite = json.loads(suite_path.read_text())
    answers = json.loads(Path(a.answers).read_text()) if a.answers else None
    arm = Path(a.arm).resolve()
    arm_text = arm.read_text()
    ids = [t for t in a.tasks.split(",") if t]
    tasks = [t for t in suite["tasks"] if not ids or t["id"] in ids]
    suite_sha_start = suite_sha(suite_path=suite_path) if a.suite else suite_sha()
    stamp = time.strftime("%Y%m%dT%H%M%S")
    arm_name = arm.stem
    outdir = RUNS / f"{stamp}-{arm_name}"
    if a.dry:
        print(json.dumps({"arm": str(arm), "tasks": [t["id"] for t in tasks],
                          "reps": a.reps, "outdir": str(outdir)}, indent=1))
        return

    results = []
    for rep in range(a.reps):
        for t in tasks:
            r = run_task(t, outdir / f"{t['id']}-r{rep+1}", arm_text, a.timeout,
                         subagent=a.subagent, usage_mode=a.usage, model=a.model or None,
                         mem_guard_mb=mem_guard_mb, mem_cap_mb=mem_cap_mb,
                         verify_timeout=verify_timeout, cost_limit=cost_limit,
                         answers=answers)
            r["rep"] = rep + 1
            print(f"{arm_name:16s} {t['id']:16s} r{rep+1} {'PASS' if r['pass'] else 'FAIL'} "
                  f"{r['wall_s']:6.1f}s", flush=True)
            results.append(r)

    passed = sum(r["pass"] for r in results)
    # Resolved identity, not the requested pattern: if the provider answered with a different
    # model than requested, the gate must see that, not the argument we passed.
    seen = {}
    for r in results:
        mi = r.get("model_ident") or {}
        if mi.get("model_provider"):
            seen[(mi.get("model_provider"), mi.get("model_resolved"),
                  mi.get("model_response"))] = mi
    ident = next(iter(seen.values()), {})
    ident_all = [f"{p}/{m}" for p, m, _ in sorted(seen)]
    over_budget = [r["id"] for r in results if r.get("budget_exceeded")]
    over_cost = [r["id"] for r in results if r.get("cost_over_limit")]
    record = {
        "stamp": stamp,
        "policy_sha": sha(HERE / "policy.json") if (HERE / "policy.json").exists() else None,
        "tag": a.tag,
        "model": a.model or None,
        "model_provider": ident.get("model_provider"),
        "model_resolved": ident.get("model_resolved"),
        "model_response": ident.get("model_response"),
        "model_identities": ident_all,      # >1 entry means the run itself drifted models
        "arm": arm_name,
        "arm_path": str(arm),
        "arm_sha": sha(arm),
        "parent": a.parent or None,
        "harness_rev": git_rev(HERE.parent),
        "suite_path": str(suite_path),
        "variant_seed": a.variant_seed or None,
        "confirm_sha": a.confirm_sha or None,
        "suite_sha": suite_sha_start,
        "suite_sha_at_end": (suite_sha(suite_path=suite_path) if a.suite else suite_sha()),
        "reps": a.reps,
        "n": len(results),
        "passed": passed,
        "pass_rate": round(passed / len(results), 4) if results else 0.0,
        "wall_s": round(sum(r["wall_s"] for r in results), 1),
        "tokens_in": sum((r.get("usage") or {}).get("input", 0) for r in results),
        "tokens_out": sum((r.get("usage") or {}).get("output", 0) for r in results),
        "cost_usd": round(sum((r.get("usage") or {}).get("cost", 0.0) for r in results), 6),
        "budget_exceeded": over_budget,
        "cost_over_limit": over_cost,        # post-run label; never a reason to fail a task
        "budget_limits": {"wall_per_task_s": a.timeout, "verifier_s": verify_timeout,
                          "memory_guard_mb": mem_guard_mb,
                          "cost_per_task_usd": cost_limit,
                          "cost_note": "post-run acceptance limit, not a spending cap"},
        "results": results,
    }
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "result.json").write_text(json.dumps(record, indent=1))
    with LEDGER.open("a") as fh:
        fh.write(json.dumps({k: record[k] for k in
                             ("stamp", "tag", "model", "model_provider", "model_resolved",
                              "model_response", "arm", "arm_sha", "parent", "harness_rev",
                              "suite_sha", "policy_sha", "reps", "n", "passed", "pass_rate",
                              "wall_s", "tokens_in", "tokens_out", "cost_usd",
                              "budget_exceeded", "cost_over_limit")}) + "\n")
    print(f"\n{arm_name}: {passed}/{len(results)} pass, {record['wall_s']}s, "
          f"tokens {record['tokens_in']}→{record['tokens_out']}, ${record['cost_usd']:.4f} → {outdir}")


if __name__ == "__main__":
    main()
