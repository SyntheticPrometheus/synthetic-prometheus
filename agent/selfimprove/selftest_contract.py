#!/usr/bin/env python3
"""Pin the frozen evaluation contract (agenda #308, roadmap P0/P1).

The contract exists to answer one question before any number is read: is the thing that scored a
candidate still on disk? These cases pin the properties that make that answer meaningful — the
same tree yields the same contract, a candidate's suite cannot silently become the contract, and a
changed fixture, policy or invocation is a named drift. The last two cases pin commit-then-reveal:
the public suite carries a commitment, not answers, and a judge answer that does not hash to it is
refused. No network, no model, no cost.

  selftest_contract.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import contract as C  # noqa: E402
import run as runner  # noqa: E402

CASES = []


def case(name):
    def deco(fn):
        CASES.append((name, fn))
        return fn
    return deco


def copy_tree(dst):
    """A removable copy of the measurement tree: the judge files, policy and suite."""
    dst.mkdir(parents=True)
    for name in (*C.JUDGE_FILES, "contract.py", "policy.json"):
        shutil.copy2(HERE / name, dst / name)
    shutil.copytree(HERE / "suite", dst / "suite",
                    ignore=shutil.ignore_patterns("__pycache__", "fixtures"))
    (dst / "suite" / "fixtures").mkdir()
    for p in (HERE / "suite" / "fixtures").glob("*.py"):
        shutil.copy2(p, dst / "suite" / "fixtures" / p.name)
    return dst


@case("the same tree yields the same contract")
def _c1():
    a, b = C.build(), C.build()
    assert a["contract_sha"] == b["contract_sha"], "two builds differ"


@case("a different suite index is the same judge, a different contract")
def _c2():
    with tempfile.TemporaryDirectory() as td:
        idx = Path(td) / "family.json"
        idx.write_text(json.dumps({"tasks": [{"id": "held-out-1"}]}))
        fam = C.build(suite_path=idx)
    dev = C.build()
    assert fam["suite"] != dev["suite"], "family index and dev suite share a hash"
    assert C.judge_part(fam) == C.judge_part(dev), "a new suite index changed the judge half"
    assert fam["contract_sha"] != dev["contract_sha"], "the suite index is not in the contract"


@case("an edited fixture is named as drift")
def _c3():
    with tempfile.TemporaryDirectory() as td:
        root = copy_tree(Path(td) / "tree")
        before = C.build(root=root)
        f = root / "suite" / "fixtures" / "_brief.py"
        f.write_text(f.read_text() + "\n# edited\n")
        after = C.build(root=root)
        bad = C.drift(before, after)
    assert any("fixtures/_brief.py" in x for x in bad), bad


@case("an edited policy is named as drift")
def _c4():
    with tempfile.TemporaryDirectory() as td:
        root = copy_tree(Path(td) / "tree")
        before = C.build(root=root)
        p = root / "policy.json"
        d = json.loads(p.read_text())
        d["gate"]["min_delta"] = 1
        p.write_text(json.dumps(d))
        bad = C.drift(before, C.build(root=root))
    assert any(x.startswith("policy:") for x in bad), bad


@case("a changed invocation is named as drift")
def _c5():
    base = C.build()
    other = json.loads(json.dumps(base))
    other["execution"]["argv"] = [*other["execution"]["argv"], "--tools", "read"]
    bad = C.drift(base, other)
    assert any("execution/argv" in x for x in bad), bad


@case("verify accepts an intact contract and refuses an edited one")
def _c6():
    with tempfile.TemporaryDirectory() as td:
        root = copy_tree(Path(td) / "tree")
        rec = Path(td) / "contract.json"
        rec.write_text(json.dumps(C.build(root=root)))
        ok = subprocess.run([sys.executable, str(root / "contract.py"), "verify",
                             "--contract", str(rec), "--suite", str(root / "suite" / "suite.json")],
                            capture_output=True, text=True)
        assert ok.returncode == 0, ok.stdout + ok.stderr
        g = root / "gate.py"
        g.write_text(g.read_text() + "\n# edited\n")
        bad = subprocess.run([sys.executable, str(root / "contract.py"), "verify",
                              "--contract", str(rec), "--suite", str(root / "suite" / "suite.json")],
                             capture_output=True, text=True)
    assert bad.returncode == 1, "an edited judge verified as intact"
    assert "judge/gate.py" in (bad.stdout + bad.stderr), bad.stdout + bad.stderr


@case("the public suite publishes a commitment, not the answers")
def _c7():
    entry = {"verify_files": {"n.txt": "7\n"}, "selftest": {"good": {"n.txt": "7\n"}}}
    task = {"id": "held-out-1", "answer_commit": runner.answer_sha(entry)}
    public = json.dumps(task)
    assert "n.txt" not in public, "the answer file leaked into the public task"
    assert "answer_commit" in public, "the public task carries no commitment"
    runner.check_commitment(task, entry)


@case("a sealed answer that does not match its commitment is refused")
def _c8():
    task = {"id": "held-out-1", "answer_commit": runner.answer_sha(
        {"verify_files": {"n.txt": "7\n"}, "selftest": {}})}
    try:
        runner.check_commitment(task, {"verify_files": {"n.txt": "8\n"}, "selftest": {}})
    except SystemExit as e:
        assert "answer_commit" in str(e), e
        return
    raise AssertionError("a forged answer passed the commitment check")


def main():
    fails = 0
    for name, fn in CASES:
        try:
            fn()
            print(f"ok   {name}")
        except Exception as e:
            fails += 1
            print(f"FAIL {name}: {e}")
    print(f"\n{len(CASES) - fails}/{len(CASES)} contract cases pass")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
