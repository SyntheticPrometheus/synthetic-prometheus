#!/usr/bin/env python3
"""Calibrate a judged-quality axis before the gate is allowed to use one.

Cycle 17 (agenda #267) left one question open: every deterministic, fully specified class is
saturated (cycles 10, 11, 12, 15, 16, 17), so the only untested axis is *quality* graded by a
model rather than a script. A model judge is only usable in a gate if it is (a) repeatable on
identical input, (b) separates a real quality difference by more than its own noise, and
(c) independent of the arm it grades. This module measures those three and prints a verdict,
so "adopt a judged axis" is a number, not an opinion.

Pre-registered acceptance rule (edit only by a new decision entry, never to fit a result):

    USABLE   repeat exact agreement 1.00 on every dimension
             AND separation(strong, weak) >= 4 of 20 total points
             AND no anchor overlap (min strong > max weak)
             AND judge model != arm model
    else     NOT_USABLE, naming the clause that failed.

  judge_calib.py --anchors            # what the three fixture anchors are
  judge_calib.py --measure [--reps 3] [--model M] [--json]
  judge_calib.py --selftest           # stub judges, no network, pins the maths
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PI = shutil.which("pi") or "/usr/bin/pi"
ANCHOR_DIR = HERE / "anchors"

RUBRIC = {
    "accuracy": "Every statement is supported by changes.csv and no fact is invented (0=wrong, "
                "4=every claim traceable).",
    "specificity": "Each change is described by what it does concretely (0=generic filler that "
                   "would fit any release, 4=names the behaviour changed).",
    "structure": "Sections, ordering and per-section grouping make the release skimmable "
                 "(0=unstructured, 4=clean grouping with counts).",
    "audience": "Written for a release-notes reader: no internal jargon or ticket-only entries "
                "(0=unreadable, 4=clear to an outside reader).",
    "consistency": "release.json and RELEASE_NOTES.md agree on version, counts and components "
                   "(0=contradictory, 4=identical facts).",
}

JUDGE_PROMPT = """You are grading a release-notes artifact against a fixed rubric.
Score each dimension 0-4 using the anchors. Be strict but fair: 2 is competent, 3 is good,
4 is exceptional. Judge only the text you are given; do not guess at files you cannot see.

RUBRIC:
{rubric}

ARTIFACT:
{artifact}

Reply with ONLY a JSON object, no prose, no code fence:
{{"accuracy": <0-4>, "specificity": <0-4>, "structure": <0-4>, "audience": <0-4>,
 "consistency": <0-4>}}
"""


def total(dims):
    return sum(dims[k] for k in RUBRIC)


def parse_scores(reply):
    m = re.search(r"\{[^{}]*\}", reply or "")
    if not m:
        raise ValueError(f"no JSON object in judge reply: {reply[:160]!r}")
    raw = json.loads(m.group(0))
    out = {}
    for k in RUBRIC:
        if k not in raw:
            raise ValueError(f"judge omitted dimension {k!r}: {raw}")
        v = raw[k]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 4:
            raise ValueError(f"judge gave out-of-range {k}={v!r}")
        out[k] = int(v)
    return out


def _run_bounded(cmd, timeout):
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = p.communicate(timeout=timeout)
        return out, err, p.returncode
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except Exception:
            pass
        out, err = p.communicate()
        return out, err, 124


def score(artifact, model=None, timeout=180, judge=None):
    """One judge call on one artifact. `judge` is a stub for selftest (callable text->str)."""
    if judge is not None:
        return parse_scores(judge(artifact))
    prompt = JUDGE_PROMPT.format(
        rubric="\n".join(f"- {k}: {v}" for k, v in RUBRIC.items()),
        artifact=artifact[:24000])
    cmd = [PI, "--no-session", "-ne", "-ns", "-nc", "-np", "--no-mcp", "--tools", "read",
           "--print"]
    if model:
        cmd += ["--model", model]
    cmd.append(prompt)
    t0 = time.time()
    out, err, rc = _run_bounded(cmd, timeout)
    if rc != 0:
        raise RuntimeError(f"judge call failed rc={rc}: {(err or out).strip()[:300]}")
    dims = parse_scores(out)
    dims["_wall_s"] = round(time.time() - t0, 1)
    return dims


def measure(anchors, reps=3, model=None, judge=None):
    """anchors: list of (name, artifact text, role in {strong, weak, floor})."""
    rows = {}
    for name, text, role in anchors:
        runs = [score(text, model=model, judge=judge) for _ in range(reps)]
        dims = {k: [r[k] for r in runs] for k in RUBRIC}
        exact = all(len(set(v)) == 1 for v in dims.values())
        rows[name] = {
            "role": role,
            "totals": [total({k: r[k] for k in RUBRIC}) for r in runs],
            "dims": {k: {"values": v, "mean": sum(v) / len(v)} for k, v in dims.items()},
            "repeat_exact": exact,
            "wall_s": runs[0].get("_wall_s", 0.0),
        }
    return rows


def verdict(rows, arm_model, judge_model):
    strong = [r for r in rows.values() if r["role"] == "strong"]
    weak = [r for r in rows.values() if r["role"] == "weak"]
    reasons = []
    if not strong or not weak:
        return {"verdict": "NOT_USABLE", "reasons": ["need one strong and one weak anchor"]}
    repeat = all(r["repeat_exact"] for r in rows.values())
    if not repeat:
        reasons.append("repeat: judge did not return identical scores on identical input")
    sep = (sum(strong[0]["totals"]) / len(strong[0]["totals"])) - \
          (sum(weak[0]["totals"]) / len(weak[0]["totals"]))
    if sep < 4:
        reasons.append(f"separation: strong-weak = {sep:.1f} of 20, need >= 4")
    if min(strong[0]["totals"]) <= max(weak[0]["totals"]):
        reasons.append(f"overlap: min strong {min(strong[0]['totals'])} <= "
                       f"max weak {max(weak[0]['totals'])}")
    if judge_model and arm_model and judge_model == arm_model:
        reasons.append("independence: the judge answered with the same model as the arm")
    return {"verdict": "USABLE" if not reasons else "NOT_USABLE",
            "separation": round(sep, 1), "repeat_exact": repeat, "reasons": reasons}


def anchors_from_fixtures():
    """Three anchors built from the pinned release-brief fixture:
    strong = the known-good compliant answer,
    weak   = the same answer with every change description flattened to filler (still compliant,
             still well structured: the only thing removed is specificity — exactly the quality
             dimension a harness arm could plausibly improve),
    floor  = the fixture's known-bad answer.
    """
    import fixtures
    suite = json.loads((HERE / "suite" / "suite.json").read_text())
    t = [x for x in suite["tasks"] if x["id"] == "release-brief"][0]
    good, bad, _tol = fixtures.selftest_answers(t)
    if not good:
        raise SystemExit("release-brief fixture has no good answer")
    text = good["RELEASE_NOTES.md"] + "\n\nrelease.json:\n" + good["release.json"]
    vague = re.sub(r"(- \[C-\d+\] \(OPS-\d+\) \w+: ).*", r"\1Various improvements.", text)
    if vague == text:
        raise SystemExit("vague anchor transform did not match the fixture")
    badtext = (bad.get("RELEASE_NOTES.md") or "") + "\n\nrelease.json:\n" + (bad.get("release.json") or "")
    return [("good", text, "strong"), ("vague", vague, "weak"), ("bad", badtext, "floor")]


# ---------------------------------------------------------------- selftest (no network)

def _stub_fixed(text):
    """A perfect judge: strong 4s, weak 2s, floor 0s, by marker."""
    if text.startswith("STRONG"):
        return '{"accuracy":4,"specificity":4,"structure":4,"audience":4,"consistency":4}'
    if text.startswith("WEAK"):
        return '{"accuracy":3,"specificity":2,"structure":2,"audience":2,"consistency":2}'
    return '{"accuracy":0,"specificity":0,"structure":0,"audience":0,"consistency":0}'


def _stub_noisy(text):
    """A judge that drifts by one point on each call: identical input, different score."""
    n = len(getattr(_stub_noisy, "calls", []))
    _stub_noisy.calls = getattr(_stub_noisy, "calls", []) + [text]
    base = 4 if text.startswith("STRONG") else 2
    v = max(0, min(4, base - (n % 2)))
    return json.dumps({k: v for k in RUBRIC})


def _stub_flat(text):
    """A judge that gives every artifact the same score: separates nothing."""
    return '{"accuracy":3,"specificity":3,"structure":3,"audience":3,"consistency":3}'


def selftest():
    anchors = [("s", "STRONG artifact", "strong"), ("w", "WEAK artifact", "weak"),
               ("f", "FLOOR artifact", "floor")]
    cases = []
    rows = measure(anchors, reps=2, judge=_stub_fixed)
    v = verdict(rows, "arm/m", "judge/m")
    cases.append(("perfect judge -> USABLE", v["verdict"] == "USABLE", v))
    _stub_noisy.calls = []
    rows = measure(anchors, reps=2, judge=_stub_noisy)
    v = verdict(rows, "arm/m", "judge/m")
    cases.append(("drifting judge -> NOT_USABLE (repeat)",
                  v["verdict"] == "NOT_USABLE" and any("repeat" in r for r in v["reasons"]), v))
    rows = measure(anchors, reps=2, judge=_stub_flat)
    v = verdict(rows, "arm/m", "judge/m")
    cases.append(("flat judge -> NOT_USABLE (separation)",
                  v["verdict"] == "NOT_USABLE" and any("separation" in r for r in v["reasons"]), v))
    rows = measure(anchors, reps=2, judge=_stub_fixed)
    v = verdict(rows, "deepseek/x", "deepseek/x")
    cases.append(("self-judging model -> NOT_USABLE (independence)",
                  v["verdict"] == "NOT_USABLE" and any("independence" in r for r in v["reasons"]), v))
    bad = 0
    for name, ok, detail in cases:
        print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f"  {detail}"))
        bad += 0 if ok else 1
    print("judge_calib ok" if not bad else f"{bad} broken case(s)")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--anchors", action="store_true")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--model", default="")
    ap.add_argument("--arm-model", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        raise SystemExit(selftest())
    anchors = anchors_from_fixtures()
    if a.anchors or not a.measure:
        for name, text, role in anchors:
            print(f"{name:6s} {role:6s} {len(text):6d} chars  {text[:60]!r}")
        return
    rows = measure(anchors, reps=a.reps, model=a.model or None)
    v = verdict(rows, a.arm_model, a.model)
    rep = {"anchors": {k: {kk: vv for kk, vv in r.items() if kk != "dims"}
                       for k, r in rows.items()},
           "dims": {k: {kk: r["dims"][kk]["values"] for kk in RUBRIC} for k, r in rows.items()},
           "verdict": v, "reps": a.reps, "judge_model": a.model or "default"}
    if a.json:
        print(json.dumps(rep, indent=1))
    else:
        for name, r in rows.items():
            print(f"{name:6s} {r['role']:6s} totals={r['totals']} exact_repeat={r['repeat_exact']} "
                  f"{r['wall_s']}s")
        print(json.dumps(v, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
