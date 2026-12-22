#!/usr/bin/env python3
"""Parent selection over the self-improvement ledger archive (DGM, task #1082).

  archive.py [--ledger PATH] [--policy best|sample] [--json]
  archive.py --check [--ledger PATH] [--arms-dir DIR] [--json]

Contract:
  input     the append-only ledger (default selfimprove/ledger.jsonl), which records one row per
            arm run with `parent`, `n`, `passed` and (from task #1082) `credit` — a per-task map
            `{task_id: [passes, reps]}`.
  output    `PARENT <arm> policy=<p> score=<f> depth=<n> tasks=<p>/<n>` on stdout, or one JSON
            object with --json; --check prints the archive report and never modifies anything.
  fails     exit 2 when no row carries per-task credit: adoption is conditional on the suite
            reporting partial credit, because `passed/n` alone cannot tell a near-miss from an
            unrelated failure (research/rr/darwin-godel-machine-and-open-ended-self-improving-agents.md).
            exit 1 when the ledger is unreadable or --policy sample has nothing to sample.
  frozen    The decision this encodes: a variant is kept in the archive even when it scores below
            its parent, so the next mutation may extend it. Selection is deterministic for the
            same ledger bytes — `sample` hashes the ledger, `best` sorts by scored credit — so a
            replay over identical input cannot change its answer.

What counts as archive parenting: a parent that is neither `base` nor null. The reader cannot make
such a parent appear; it can only pick one once the ledger has per-task credit to rank.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "ledger.jsonl"
ARMS = HERE / "arms"


class ArchiveUnavailable(Exception):
    """No row carries per-task credit, so archive ranking would be a guess."""


def load(path=None):
    p = Path(path) if path else LEDGER
    try:
        rows = [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()]
    except (OSError, ValueError) as e:
        raise SystemExit(f"archive: cannot read ledger {p}: {e}")
    return rows


def credit(row):
    """Per-task [passes, reps] for one ledger row; {} when the row predates task #1082."""
    raw = row.get("credit")
    if not isinstance(raw, dict):
        return {}
    out = {}
    for task, val in raw.items():
        if isinstance(val, (list, tuple)) and len(val) == 2:
            passed, reps = int(val[0]), int(val[1])
        elif isinstance(val, dict):
            passed, reps = int(val.get("passed", 0)), int(val.get("reps", 0))
        else:
            continue
        if reps > 0:
            out[str(task)] = [passed, reps]
    return out


def has_partial_credit(rows):
    return any(credit(r) for r in rows)


def score(row):
    c = credit(row)
    if not c:
        return 0.0
    return round(sum(p / n for p, n in c.values()) / len(c), 6)


def latest_by_arm(rows):
    """Newest row per arm (stamps sort lexicographically as UTC timestamps)."""
    latest = {}
    for r in rows:
        arm = r.get("arm")
        if not arm:
            continue
        if arm not in latest or str(r.get("stamp", "")) >= str(latest[arm].get("stamp", "")):
            latest[arm] = r
    return latest


def lineage_depth(arm, latest, cap=None):
    """Hops from `base` to `arm`; None when the chain names an arm the ledger never ran."""
    cap = cap or (len(latest) + 1)
    depth = 0
    seen = set()
    cur = arm
    while cur and cur != "base":
        if cur in seen or depth > cap:
            return None
        seen.add(cur)
        row = latest.get(cur)
        if row is None:
            return None
        cur = row.get("parent")
        depth += 1
    return depth


def candidates(rows, require_arm_dir=None):
    latest = latest_by_arm(rows)
    out = []
    for arm, row in latest.items():
        if arm == "base":
            continue
        c = credit(row)
        if not c:
            continue
        depth = lineage_depth(arm, latest)
        if depth is None:
            continue
        if require_arm_dir and not (Path(require_arm_dir) / f"{arm}.md").is_file():
            continue
        out.append({"arm": arm, "score": score(row), "depth": depth,
                    "tasks": sum(1 for _ in c), "stamp": row.get("stamp"),
                    "credit": c})
    return out


def select(rows, policy="best", ledger_bytes=b"", require_arm_dir=None):
    if not has_partial_credit(rows):
        raise ArchiveUnavailable(
            "no ledger row carries per-task credit; archive parenting stays off until the suite "
            "reports partial credit (run.py records `credit` from #1082 onward)")
    cands = candidates(rows, require_arm_dir=require_arm_dir)
    if not cands:
        # A credited archive holding only its seed has nothing to sample yet: the first mutation
        # descends from base, and the second is the first real archive parent.
        latest = latest_by_arm(rows)
        base = latest.get("base")
        if base is not None and credit(base):
            return {"arm": "base", "score": score(base), "depth": 0,
                    "tasks": len(credit(base)), "stamp": base.get("stamp"),
                    "credit": credit(base), "policy": "seed", "candidates": 0}
        raise ArchiveUnavailable("no archived arm has a complete lineage and per-task credit")
    cands.sort(key=lambda c: (-c["score"], -c["depth"], c["arm"]))
    if policy == "best":
        chosen = cands[0]
    elif policy == "sample":
        # Deterministic sample over the archive as it stands: same ledger -> same parent.
        h = hashlib.sha256(ledger_bytes + b"archive-parent-v1").digest()
        chosen = cands[int.from_bytes(h[:8], "big") % len(cands)]
    else:
        raise SystemExit(f"archive: unknown policy {policy!r} (best|sample)")
    chosen = dict(chosen)
    chosen["policy"] = policy
    chosen["candidates"] = len(cands)
    return chosen


def integrity(rows, arms_dir=None):
    """Parent names that do not resolve to a ledger arm or an arm file, deduplicated."""
    latest = latest_by_arm(rows)
    known = set(latest) | {"base"}
    arms_dir = Path(arms_dir) if arms_dir else ARMS
    bad = []
    for arm, row in sorted(latest.items()):
        parent = row.get("parent")
        if parent in (None, "", "base") or parent in known:
            continue
        if (arms_dir / f"{parent}.md").is_file():
            continue
        bad.append(f"{arm}->{parent}")
    return bad


def report(rows, arms_dir=None):
    latest = latest_by_arm(rows)
    non_base = sorted(a for a, r in latest.items()
                      if r.get("parent") not in (None, "", "base"))
    out = {"rows": len(rows), "arms": len(latest),
           "partial_credit_rows": sum(1 for r in rows if credit(r)),
           "non_base_parent_arms": non_base,
           "broken_parents": integrity(rows, arms_dir)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="archive.py")
    ap.add_argument("--ledger", default="")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--policy", default="best", choices=("best", "sample"))
    ap.add_argument("--arms-dir", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    path = Path(a.ledger) if a.ledger else LEDGER
    rows = load(path)
    arms_dir = Path(a.arms_dir) if a.arms_dir else ARMS
    rep = report(rows, arms_dir)

    if a.check:
        if a.json:
            print(json.dumps(rep, indent=1, sort_keys=True))
        else:
            print(f"rows {rep['rows']} arms {rep['arms']} "
                  f"partial-credit {rep['partial_credit_rows']} "
                  f"non-base-parents {len(rep['non_base_parent_arms'])} "
                  f"broken-parents {len(rep['broken_parents'])}")
            if rep["broken_parents"]:
                print("BROKEN " + ", ".join(rep["broken_parents"]))
        if not has_partial_credit(rows):
            print("archive parenting: OFF (no per-task credit in the ledger yet)", file=sys.stderr)
            return 2
        return 0

    try:
        sel = select(rows, policy=a.policy, ledger_bytes=path.read_bytes(),
                     require_arm_dir=arms_dir if a.arms_dir else None)
    except ArchiveUnavailable as e:
        print(f"archive parenting: OFF — {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(sel, indent=1, sort_keys=True))
    else:
        print(f"PARENT {sel['arm']} policy={sel['policy']} score={sel['score']:.3f} "
              f"depth={sel['depth']} tasks={sel['tasks']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
