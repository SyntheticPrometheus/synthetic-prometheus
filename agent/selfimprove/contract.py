#!/usr/bin/env python3
"""The evaluation contract: everything that decides a score, frozen independently of the candidate.

A run has two halves. The candidate (an arm file) is the thing being measured. Everything else —
the suite index, every fixture generator, the runner/verifier/judge code, the policy thresholds,
and the execution manifest (how pi is invoked, with which tools, under which resource bounds) — is
the *contract*. If any of that changes between freezing a candidate and deciding on it, the two
numbers are not comparable and the confirmation must be void, however good it looks.

  contract.py show   [--suite PATH]              # print the contract a current tree would produce
  contract.py verify --contract FILE [--suite PATH]

`confirm.py freeze` records this object in the freeze manifest; `confirm.py build` verifies the
judge half is unchanged (the suite half necessarily changes: the family is new) and records the
family contract; `confirm.py decide` re-verifies it. The candidate's bytes and seed live in the
freeze manifest, never in `contract_sha`, so a contract is one object shared by every candidate.

Honest scope: this binds the *judge and the invocation* to bytes. The arm now runs inside
`bin/pi-sandbox` (task #413), so a path the arm knows is not enough: the wall mounts only the task
workdir and the pi install, the sealed answers are absent from its filesystem, and the provider key
is injected host-side. The commitment (`confirm.py build`) still catches a post-hoc answer edit,
which the wall cannot: the wall stops reads, not a rewritten judge.
"""
import argparse
import ast
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
JUDGE_FILES = ("run.py", "fixtures.py", "gate.py", "audit.py", "confirm.py")
# confirm.py's own prints are the verdict text a person reads; nothing parses them and they decide
# no score. They are excluded from its judge hash so a wording fix cannot void every frozen family
# (2026-12-26, task #1188). run.py's print is the data channel and gate.py's text is read back by
# decide, so those two stay byte-hashed.
MESSAGE_ONLY = ("confirm.py",)
DEFAULT_SUITE = HERE / "suite" / "suite.json"
FIXTURES = HERE / "suite" / "fixtures"
VERSION = 1


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    return sha_bytes(Path(p).read_bytes())


def _message_statement(node):
    """A statement that only speaks to a person: a print call or a bare docstring."""
    if not isinstance(node, ast.Expr):
        return False
    v = node.value
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "print":
        return True
    return isinstance(v, ast.Constant) and isinstance(v.value, str)


def judge_sha(p):
    """The hash recorded in the contract's judge map. Byte-exact except for MESSAGE_ONLY files,
    whose message statements are dropped from the syntax tree first: formatting is not judging."""
    p = Path(p)
    src = p.read_text()
    if p.name not in MESSAGE_ONLY:
        return sha_bytes(src.encode())
    tree = ast.parse(src)
    for node in ast.walk(tree):
        for field in ("body", "orelse", "finalbody"):
            stmts = getattr(node, field, None)
            if isinstance(stmts, list):
                setattr(node, field, [s for s in stmts if not _message_statement(s)])
    return sha_bytes(ast.dump(tree, annotate_fields=True, include_attributes=False).encode())


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def pi_ident():
    """Which binary and version executes the arm. An upgrade between freeze and decide is a
    different measurement contract even when every file under selfimprove/ is unchanged."""
    path = shutil.which("pi") or "/usr/bin/pi"
    version = ""
    try:
        p = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=10)
        version = (p.stdout or p.stderr).strip().splitlines()[0][:200]
    except Exception as e:                      # an unreadable version is recorded as such
        version = f"<unreadable: {type(e).__name__}>"
    return {"path": path, "version": version}


def build(suite_path=None, root=None):
    """The contract of the tree as it is now. `suite_path` selects the index (the dev suite or a
    generated confirmation family); fixtures, judge code and policy are always the same files."""
    import run as runner                        # the invocation and bounds are read from the runner

    base = Path(root) if root else HERE
    index = Path(suite_path) if suite_path else base / "suite" / "suite.json"
    if not index.is_file():
        raise SystemExit(f"contract: suite not found: {index}")
    fixtures = {p.name: sha_file(p) for p in sorted((base / "suite" / "fixtures").glob("*.py"))}
    judge = {name: judge_sha(base / name) for name in JUDGE_FILES}
    execution = {
        "pi": pi_ident(),
        "argv": [runner.PI, *runner.AGENT_FLAGS, "--tools", runner.DEFAULT_TOOLS,
                 "--mode", "json", "--append-system-prompt", "<arm>", "<prompt>"],
        "subagent": {"argv_extra": ["-e", str(runner.SUBAGENT_EXT)],
                     "tools": runner.DEFAULT_TOOLS + ",subagent"},
        "cwd": "runs/<stamp>/<arm>/<task>-r<rep>, seeded with the task's files only",
        "env": "PI_* stripped; the arm is the only harness layer enabled",
        "sandbox": {"when": "default for a cloud model; --no-sandbox only for local/*, which has "
                             "no credential gateway",
                    # a host path here is a hash of this machine, not of the contract: the
                    # selftest copies the tree and the two builds then differ (2026-12-10)
                    "wall": "bin/pi-sandbox",
                    "mounts": ["--rw <task dir>", "--rw <credential-free agent dir>",
                               "--ro <pi install>"],
                    "egress": "--net proxy --upstream <provider> --inject-auth <provider>: the "
                              "provider is the only origin and the key is added host-side",
                    "sealed": "confirm/<sha>/sealed/ is not mounted; run.py --selftest-sandbox "
                              "proves an absolute read fails"},
        "verifier": {"shell": "bash -c <task.verify>", "cwd": "task dir",
                     "when": "after the arm run", "isolated": "own session, group-killed"},
        "oracle": {"when": "task.oracle set and a probe fails with turns left",
                   "probe": "bash -c <task.oracle.cmd>, cwd=task dir; the judge program is written "
                            "to a 0700 dir OUTSIDE cwd and {oracle} is its path",
                   "feedback": "the failing case (input, expected, got) is appended to the "
                               "original prompt for the next turn; files persist",
                   "max_turns": "task.oracle.max_turns (default 1 = single-turn, unchanged)",
                   "verify": "bash -c <task.verify> after the last turn, {oracle} substituted; "
                             "a pass needs the full case set, not just the probed subset"},
        "resource": runner.run_policy(),
        "seed": "sha256(arm_sha + 16 random bytes), recorded before any candidate result",
        "answers": "public suite carries answer_commit only; verify_files are revealed after the "
                   "run from the sealed store and checked against that commitment",
    }
    payload = {
        "version": VERSION,
        "suite": sha_file(index),
        "fixtures": fixtures,
        "judge": judge,
        "policy": sha_file(base / "policy.json"),
        "execution": execution,
    }
    payload["contract_sha"] = sha_bytes(canonical(payload).encode())
    return payload


def judge_part(c):
    """The half that must be identical for every candidate. The suite index is excluded because a
    confirmation family is generated after the freeze by design."""
    return {k: c.get(k) for k in ("version", "fixtures", "judge", "policy", "execution")}


def drift(old, new):
    """Human-readable differences between the judge halves of two contracts (empty = same)."""
    a, b = judge_part(old or {}), judge_part(new or {})
    out = []
    for section in ("version", "policy"):
        if a.get(section) != b.get(section):
            out.append(f"{section}: {str(a.get(section))[:12]} -> {str(b.get(section))[:12]}")
    for section in ("fixtures", "judge"):
        ka, kb = a.get(section) or {}, b.get(section) or {}
        for name in sorted(set(ka) | set(kb)):
            if ka.get(name) != kb.get(name):
                out.append(f"{section}/{name}: {str(ka.get(name))[:12]} -> {str(kb.get(name))[:12]}")
    if a.get("execution") != b.get("execution"):
        ea, eb = a.get("execution") or {}, b.get("execution") or {}
        for key in sorted(set(ea) | set(eb)):
            if ea.get(key) != eb.get(key):
                out.append(f"execution/{key} changed")
    return out


def verify(path, suite_path=None, root=None):
    """Compare a recorded contract file against the current tree. Returns a list of mismatches;
    an empty list means the contract that scored a run is the contract on disk now. Pass the same
    `suite_path` the contract was built from to compare the index too; without it only the judge
    half is compared (a family's index is not the dev suite)."""
    rec = json.loads(Path(path).read_text())
    now = build(suite_path=suite_path or None, root=root)
    bad = drift(rec, now)
    if suite_path and rec.get("suite") != now["suite"]:
        bad.append(f"suite: {str(rec.get('suite'))[:12]} -> {str(now['suite'])[:12]}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("--suite", default="")
    v = sub.add_parser("verify")
    v.add_argument("--contract", required=True)
    v.add_argument("--suite", default="")
    a = ap.parse_args()
    if a.cmd == "show":
        print(json.dumps(build(suite_path=a.suite or None), indent=1))
        return 0
    bad = verify(a.contract, suite_path=a.suite or None)
    for line in bad:
        print("DRIFT:", line)
    print("contract intact" if not bad else f"contract changed ({len(bad)} item(s))")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
