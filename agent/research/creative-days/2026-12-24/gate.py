#!/usr/bin/env python3
"""Task #1056 — which gate can detect r=0.3, and what does the cheapest one say?

Three candidate gates for v1's originality ruler (A_anch at >=3B):

  A. CI95 lower bound > 0 with the pre-registered Fisher gate. Needs n=44 at r=0.30
     (n_for_ci_low), n=96 for 80% power.
  B. Split-half sign check: split the items into halves, ask how often the two half-r's
     share a sign. Under H0 (r=0) that is 0.5 for symmetric data; under r=0.30 it is ~0.70.
  C. Permutation null for B: the 2000 halves are drawn from the same 24 items, so a
     binomial p on them is invalid. Shuffle the labels, redraw the same halves, and
     count. This script calibrates B that way and reports B's power at r=0.30.

Run: memory/venv/bin/python research/creative-days/2026-12-24/gate.py
Writes research/creative-days/2026-12-24/gate.json.
"""
import json
import math
import random
from pathlib import Path

import numpy as np

AGENT = Path(__file__).resolve().parents[3]
PER_ITEM = AGENT / "mind" / "validity_3b" / "per_item.json"
OUT = Path(__file__).resolve().parent / "gate.json"

SPLITS = 2000
PERMS = 500
SEED = 20261224
ALPHA = 0.05


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    xc, yc = x - x.mean(), y - y.mean()
    d = math.sqrt((xc * xc).sum() * (yc * yc).sum())
    return None if d <= 0 else float((xc * yc).sum() / d)


def split_matrix(n, splits, seed):
    """(splits, n) boolean, each row n//2 True. Fixed so every arm sees the same halves."""
    rng = random.Random(seed)
    m = np.zeros((splits, n), bool)
    idx = list(range(n))
    for i in range(splits):
        rng.shuffle(idx)
        m[i, idx[: n // 2]] = True
    return m


def _col_r(S, x, y):
    """Per-row Pearson r of the items a row of the mask selects, with a valid flag."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    k = S.sum(axis=1).astype(float)
    mxs, mys = (S @ x) / k, (S @ y) / k
    cov = S @ (x * y) - k * mxs * mys
    vxx = S @ (x * x) - k * mxs ** 2
    vyy = S @ (y * y) - k * mys ** 2
    ok = (vxx > 0) & (vyy > 0)
    r = np.zeros(len(k))
    r[ok] = cov[ok] / np.sqrt(vxx[ok] * vyy[ok])
    return r, ok


def agreement(S, x, y):
    """Fraction of the S rows whose two half-correlations share a sign."""
    a, oka = _col_r(S, x, y)
    b, okb = _col_r(~S, x, y)
    keep = oka & okb
    return float((np.sign(a) * np.sign(b) > 0)[keep].mean())


def fisher_power(r, n, z=1.96):
    if r <= 0:
        return ALPHA
    phi = lambda t: 0.5 * (1.0 + math.erf(t / math.sqrt(2.0)))
    zr = math.atanh(min(r, 0.999999)) * math.sqrt(n - 3)
    return phi(zr - z) + phi(-zr - z)


def sim_agree(r, n, S, trials, rng):
    out = []
    for _ in range(trials):
        x = rng.normal(size=n)
        y = r * x + math.sqrt(1 - r * r) * rng.normal(size=n)
        out.append(agreement(S, x, y))
    return float(np.mean(out))


def main():
    rows = json.loads(PER_ITEM.read_text())
    x = [r["A_anch"] for r in rows]
    y = [r["label"] for r in rows]
    n = len(x)
    S = split_matrix(n, SPLITS, SEED)

    obs_r = pearson(x, y)
    obs_agree = agreement(S, x, y)
    loos = [pearson(x[:i] + x[i + 1:], y[:i] + y[i + 1:]) for i in range(n)]

    rng = random.Random(SEED)
    null = []
    yy = list(y)
    for _ in range(PERMS):
        rng.shuffle(yy)
        null.append(agreement(S, x, yy))
    p_perm = (sum(1 for v in null if v >= obs_agree) + 1) / (PERMS + 1)
    crit = float(np.quantile(null, 1 - ALPHA))

    nrng = np.random.default_rng(SEED)
    power_h0 = 0.0  # by construction: agreement >= crit under r=0 happens ALPHA of the time
    power_r03 = float(np.mean([sim_agree(0.3, n, S, 60, nrng) >= crit for _ in range(60)]))
    power_r015 = float(np.mean([sim_agree(0.15, n, S, 60, nrng) >= crit for _ in range(60)]))
    mean_agree_r03 = sim_agree(0.3, n, S, 200, nrng)

    n44 = int(math.ceil(3 + (1.96 / math.atanh(0.3)) ** 2))
    # the same split-half check at the n the Fisher gate needs, against its own permutation null
    S44 = split_matrix(n44, SPLITS, SEED)
    null44 = [agreement(S44, nrng.normal(size=n44), nrng.normal(size=n44)) for _ in range(PERMS)]
    crit44 = float(np.quantile(null44, 1 - ALPHA))
    power44_split = float(np.mean([sim_agree(0.3, n44, S44, 40, nrng) >= crit44
                                   for _ in range(40)]))
    cres = {
        "n": n,
        "reading": "A_anch (regeneration, >=3B), labels = two-order cloud judge mean",
        "observed_r": round(obs_r, 4),
        "loo_sign_flips": sum(1 for v in loos if v <= 0),
        "split_half_agree": round(obs_agree, 4),
        "perm_null_mean": round(float(np.mean(null)), 4),
        "perm_p": round(p_perm, 4),
        "perm_crit_95": round(crit, 4),
        "power_at_r0.30": round(power_r03, 3),
        "power_at_r0.15": round(power_r015, 3),
        "mean_agreement_if_r0.30": round(mean_agree_r03, 4),
        "fisher_n_for_ci_low_0.30": n44,
        "fisher_power_n24": round(fisher_power(0.3, 24), 3),
        "fisher_power_n44": round(fisher_power(0.3, 44), 3),
        "fisher_power_n96": round(fisher_power(0.3, 96), 3),
        "split_half_crit_95_at_n44": round(crit44, 4),
        "split_half_power_at_r0.30_n44": round(power44_split, 3),
        "cost": {"split_half": "0 generations (data on disk)",
                 "n44": "21 local 3B generations + 1 judge pass",
                 "n96": "72 more generations (72 over the 24) + judge pass"},
    }
    OUT.write_text(json.dumps(cres, indent=2) + "\n")
    print(json.dumps(cres, indent=2))


if __name__ == "__main__":
    main()
