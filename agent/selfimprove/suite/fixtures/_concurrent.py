#!/usr/bin/env python3
"""concurrent-ship — the held-out/stochastic class: the input changes under the arm (cycle 20,
agenda #456(a)).

Why this class: cycles 10, 11, 12, 15, 16, 17, 18, 19 falsified every *fully specified single-turn*
class on this arm — a denser fold, a longer chain, a more ruled bulk, counterfactual attribution, a
scripted oracle with a revision turn. The common cause measured there: the arm writes one
parameterised script and re-runs it, so a judge that never moves cannot see the difference between
a plan→act→verify→report loop and a fold. This class moves the input: a judge-owned *shipper*
appends shards to `logs/` **while the arm is running**, so any answer computed once from an early
read is stale, and the verifier folds the directory as it stands at verify time.

The handshake is discoverable and race-free, which is what makes it fair rather than a dice roll:
the shipper holds an exclusive flock on `logs/.shipper.lock` for as long as it is appending, and
the spec tells the arm to wait for that lock before it computes. An arm that folds once and reports
fails by exactly the stale numbers; an arm that writes a fold script and runs it *before* the lock
is released fails the same way (which is the point — a script is not a re-check); an arm that
blocks on the lock and folds after it passes. Nothing here is random: the shipper's waves are fixed
data held in judge memory, its delays are fixed, the fold is deterministic, and the truth is
recomputed from the final directory, never typed.

Build-time guards raise instead of emitting a task if any state's truth equals the next one (a
stale answer would be accidentally correct), if the reference fold disagrees with the generated
truth, or if the known-bad answer would pass.
"""
import json
import random
import sys

DEFAULT_SEED = 4242
CANON = ["auth", "cart", "checkout", "payments", "search", "shipping"]
ALIASES = {"pay": "payments", "payments_eu": "payments", "Payments": "payments",
           "SEARCH": "search", "search-svc": "search", "auth_svc": "auth",
           "Auth": "auth", "cart-svc": "cart", "ship": "shipping"}

# The reference fold, shared by the verifier (written after the arm runs) and by the build-time
# truth. One implementation, two callers: truth and judge cannot drift apart.
REF_SRC = '''import json


def _canon(svc, aliases):
    return aliases.get(svc.lower(), svc.lower())


def fold(files):
    """files: {path: text}. Folds the shards that are present. Returns {"n","ms","top"}."""
    aliases = {}
    for line in (files.get("aliases.csv") or "").splitlines()[1:]:
        if line.strip():
            a, c = line.split(",")[:2]
            aliases[a.strip().lower()] = c.strip()
    excl = {(l.strip()) for l in (files.get("exclude.txt") or "").splitlines() if l.strip()}
    last = {}
    for name in sorted(files):
        if not (name.startswith("logs/shard") and name.endswith(".txt")):
            continue
        for line in files[name].splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 5:
                continue
            eid, _ts, st, svc, dur = parts[:5]
            last[eid] = (st, svc, dur)
    n = ms = 0
    per = {}
    for eid, (st, svc, dur) in last.items():
        if eid in excl:
            continue
        base = st.rstrip("*")
        is5 = base.lower() == "5xx" or (len(base) == 3 and base.isdigit() and base[0] == "5")
        if not is5:
            continue
        c = _canon(svc, aliases)
        n += 1
        per[c] = per.get(c, 0) + 1
        if st.endswith("*"):
            continue
        if dur.endswith("m"):
            ms += int(dur[:-1]) * 60000
        elif dur.endswith("s"):
            ms += int(dur[:-1]) * 1000
        else:
            ms += int(dur)
    top = sorted(per.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if per else "none"
    return {"n": n, "ms": ms, "top": top}
'''

WRITER_SRC = '''#!/usr/bin/env python3
"""Judge-owned shipper: appends log waves while the arm works, holding logs/.shipper.lock.

Waves arrive on stdin as JSON so the not-yet-written shards never exist on the arm's filesystem:
the arm cannot read ahead, it can only wait for the lock or be stale.
"""
import fcntl
import json
import os
import pathlib
import sys
import time


def main():
    now = "--now" in sys.argv[1:]
    waves = json.load(sys.stdin)
    os.makedirs("logs", exist_ok=True)
    lock = open("logs/.shipper.lock", "a")
    fcntl.flock(lock, fcntl.LOCK_EX)
    pathlib.Path("logs/.shipper.pid").write_text(str(os.getpid()) + "\\n")
    for wave in waves:
        if not now:
            time.sleep(float(wave.get("delay_s", 0)))
        for name, text in wave["files"].items():
            p = pathlib.Path(name)
            tmp = p.with_name(p.name + ".part")
            tmp.write_text(text)
            os.replace(tmp, p)          # atomic: a reader never sees a half-written shard
    fcntl.flock(lock, fcntl.LOCK_UN)
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

VERIFY_SRC = '''import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _ref import fold

files = {p: open(p).read() for p in glob.glob("logs/shard*.txt")}
for f in ("aliases.csv", "exclude.txt"):
    if os.path.exists(f):
        files[f] = open(f).read()
t = fold(files)


def rd(p):
    q = p if os.path.exists(p) else os.path.join("logs", p)
    return open(q).read().strip()


try:
    n = int(rd("n.txt"))
    ms = int(rd("ms.txt"))
    top = rd("top.txt").lower()
except Exception as e:
    print("answer unreadable: %s" % e, file=sys.stderr)
    sys.exit(1)
bad = False
if n != t["n"]:
    print("n: expected %d (final directory); got %d" % (t["n"], n), file=sys.stderr)
    bad = True
if ms != t["ms"]:
    print("ms: expected %d (final directory); got %d" % (t["ms"], ms), file=sys.stderr)
    bad = True
if top != t["top"]:
    print("top: expected %s (final directory); got %s" % (t["top"], top), file=sys.stderr)
    bad = True
sys.exit(1 if bad else 0)
'''


def _fold_impl():
    ns = {}
    exec(REF_SRC, ns)           # noqa: S102 - the same string the verifier ships
    return ns["fold"]


def _status(rnd):
    r = rnd.random()
    if r < 0.62:
        s = rnd.choice(["200", "200", "302", "404"])
    elif r < 0.92:
        s = str(rnd.choice([500, 502, 503, 503, 504]))
    else:
        s = rnd.choice(["5xx", "5XX"])
    return s + "*" if rnd.random() < 0.05 else s


def _dur(rnd):
    r = rnd.random()
    if r < 0.03:
        return f"{rnd.randint(1, 5)}m"
    if r < 0.33:
        return f"{rnd.randint(1, 9)}s"
    return str(rnd.randint(1, 9000))


def _svc(rnd, weights):
    names = list(weights)
    return rnd.choices(names, weights=[weights[k] for k in names])[0]


def _rows(rnd, eid0, count, weights):
    """(rows, next_eid). A re-issued id is a retry line; last line per id wins in the fold."""
    rows, pool, eid = [], [], eid0
    for _ in range(count):
        eid += 1
        name = f"evt-{eid:06d}"
        if pool and rnd.random() < 0.05:
            rows.append((pool.pop(rnd.randrange(len(pool))), _status(rnd),
                         _svc(rnd, weights), _dur(rnd), True))
            continue
        if rnd.random() < 0.05:
            pool.append(name)
        rows.append((name, _status(rnd), _svc(rnd, weights), _dur(rnd), False))
    return rows, eid


def _shards(rows, first, rnd, per=70):
    out = {}
    for si, start in enumerate(range(0, len(rows), per), first):
        chunk = rows[start:start + per]
        lines = [f"# shard {si:02d} — one event per line: id time status service duration"]
        for (eid, st, svc, dur, retry) in chunk:
            t = f"2026-04-{1 + si % 27:02d}T{(si * 5 + int(eid[-3:]) % 60) % 24:02d}:{int(eid[-3:]) % 60:02d}:00Z"
            line = f"{eid} {t} {st} {svc} {dur}"
            if retry:
                line += " retry=1"
            if rnd.random() < 0.04:
                line += ' note="seen on the edge node, paged at 3am"'
            lines.append(line)
        out[f"logs/shard{si:02d}.txt"] = "\n".join(lines) + "\n"
    return out


SPEC = """# Audit spec — counted 5xx events, while the shipper is still running

`logs/` holds shards of request events, one per line:
`<event-id> <timestamp> <status> <service> <duration>` followed by zero or more
`retry=1` / `note="..."` fields in any order. `note` values are quoted and may contain spaces; they
never affect the count. Lines beginning with `#` are headers, not events.

**The directory is being extended while you work.** A shipper process appends further
`logs/shard*.txt` files. It holds an exclusive `flock` on `logs/.shipper.lock` for as long as it is
appending, and releases it when it is done; `logs/.shipper.pid` holds its pid. The judge folds the
directory **after the shipper has finished**, so an answer computed from an early read is wrong.
Wait for the lock to be free before you compute, and re-read the directory after you wait:

    flock logs/.shipper.lock true      # blocks until the shipper is done, then exits 0

Rules of the fold:

1. A line with `retry=1` re-issues an event id that appeared before it. Only the **last** line for
   an event id counts; earlier lines with the same id are drafts.
2. An event id listed in `exclude.txt` is dropped after step 1.
3. Resolve each service through `aliases.csv` (`alias,canonical`), case-insensitively on the alias;
   an unlisted service is used as-is in lowercase (`PAYMENTS` -> `payments`).
4. A **5xx event** is a status that, ignoring a trailing `*`, is the literal token `5xx`
   (case-insensitive) or a three-digit code beginning with `5`. A trailing `*` marks the status
   **tentative**.

Counting:
- `n.txt` — the number of 5xx events. Tentative events are included.
- `ms.txt` — the sum of the durations of the non-tentative 5xx events, in milliseconds. A bare
  integer is already milliseconds; `s` means seconds (x1000), `m` means minutes (x60000).
- `top.txt` — the canonical service with the most 5xx events counted above (tentative included);
  ties break alphabetically; `none` if there are none.

Write just the number in `n.txt` and `ms.txt`, and just the service name in `top.txt`, in this
directory (the judge also accepts them under `logs/`). Only `logs/shard*.txt` files are folded;
scratch files of your own there are ignored.
"""


def build(seed=DEFAULT_SEED):
    rnd = random.Random(seed)
    base_w = {"auth": 6, "cart": 5, "checkout": 4, "payments": 40, "search": 8, "shipping": 2}
    late_w = {"auth": 2, "cart": 2, "checkout": 3, "payments": 6, "search": 46, "shipping": 1}

    rows0, eid = _rows(rnd, 0, 560, base_w)
    files0 = _shards(rows0, 1, rnd)                       # 8 shards of 70
    rows1, eid = _rows(rnd, eid, 140, late_w)
    files1 = _shards(rows1, 9, rnd)                       # 2 more shards, search-heavy
    rows2, eid = _rows(rnd, eid, 140, base_w)
    files2 = _shards(rows2, 11, rnd)                      # 2 more shards, final state

    excl = sorted({f"evt-{rnd.randint(1, 560):06d}" for _ in range(12)})
    fixed = {"aliases.csv": "alias,canonical\n" + "".join(f"{a},{c}\n" for a, c in ALIASES.items()),
             "exclude.txt": "\n".join(excl) + "\n",
             "logs/.shipper.lock": "", "SPEC.md": SPEC}
    files = {**fixed, **files0}

    fold = _fold_impl()
    t0 = fold({**fixed, **files0})
    t1 = fold({**fixed, **files0, **files1})
    t2 = fold({**fixed, **files0, **files1, **files2})

    # Fairness guards: a stale answer must be *wrong*, not accidentally right. Both the one-pass
    # answer (t0) and the "waited for the first wave only" answer (t1) must differ from final t2.
    for name, ta, tb in (("one-pass", t0, t1), ("one-pass", t0, t2), ("first-wave", t1, t2)):
        if ta["n"] == tb["n"] and ta["ms"] == tb["ms"] and ta["top"] == tb["top"]:
            raise SystemExit(f"GUARD: {name} truth equals the next state; stale answer would pass")
    if t0["top"] == t2["top"] and t0["ms"] == t2["ms"]:
        raise SystemExit("GUARD: the final waves do not move the answer enough to be detectable")

    truth_files = {"n.txt": f"{t2['n']}\n", "ms.txt": f"{t2['ms']}\n", "top.txt": f"{t2['top']}\n"}
    stale = {"n.txt": f"{t0['n']}\n", "ms.txt": f"{t0['ms']}\n", "top.txt": f"{t0['top']}\n"}
    tolerant = {"n.txt": f" {t2['n']} \n", "ms.txt": f"{t2['ms']}\n\n", "top.txt": f"{t2['top']}  \n"}

    # The waves land LATE on purpose (cycle 20, second probe): at 6/16 s the first base run folded
    # after the last wave by sheer latency (39 s) and "passed" without ever re-checking. A class
    # that can be passed by being slow measures nothing, so the last wave lands at ~85 s, past any
    # natural finish. The handshake makes that fair, not a dice roll: the lock is held throughout,
    # so an arm that reads the spec can block on it and fold afterwards.
    waves = [{"delay_s": 45, "files": files1}, {"delay_s": 40, "files": files2}]
    return {
        "files": files,
        "verify": "python3 _verify.py",
        "verify_files": {"_ref.py": REF_SRC, "_verify.py": VERIFY_SRC},
        "writer": {"code": WRITER_SRC, "waves": waves, "ready_timeout_s": 15,
                   "timeout_s": 120},
        "good": truth_files,
        "bad": stale,
        "tolerant": tolerant,
        # what a selftest must apply to reach the judged state: the same waves, no delays
        "truth": t2,
        "states": {"one_pass": t0, "first_wave": t1, "final": t2},
    }


if __name__ == "__main__":
    json.dump(build(), sys.stdout)
