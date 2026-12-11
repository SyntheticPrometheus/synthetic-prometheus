#!/usr/bin/env python3
"""creative-floor eval — can a text metric tell a padded pool from an honest one?

Ground truth: fixtures.json, 10 pools of 6 variants. Five honest (six distinct mechanisms
from real episodes), five padded (three mechanisms + three restatements, operator labels
relabelled so the entry/operator floor of `pi-mind log creativity` cannot see the padding).
`kept` is the reader's label per variant; reader-kept rate = mean kept.

Metric under test: `distinct` = number of clusters when variants are joined by
cosine similarity >= t (union-find on MiniLM embeddings), and `pool_rate = distinct / n`.
It is order-independent, needs no labels, and costs one embedding pass.

Reported per threshold t: honest pools at 6 distinct, padded pools at 3, separation and the
MAE between pool_rate and the reader-kept rate. The shipped threshold is the one with the
widest margin between the two arms, not the one with the best score on today's fixtures.

Usage: memory/venv/bin/python research/creative-floor/eval.py [--json]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGENT = HERE.parent.parent
sys.path.insert(0, str(AGENT / "bin"))

import mem as M  # noqa: E402  (same MiniLM ONNX model as pi-mind)


def sims(pool):
    ds = [v["desc"] for v in pool["variants"]]
    V = M.embed(ds)
    return [[float(V[i] @ V[j]) for j in range(len(ds))] for i in range(len(ds))]


def distinct(S, t):
    """Union-find clusters over sim >= t; the cluster count is the effective pool size."""
    n = len(S)
    p = list(range(n))

    def find(x):
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    for i in range(n):
        for j in range(i + 1, n):
            if S[i][j] >= t:
                a, b = find(i), find(j)
                if a != b:
                    p[a] = b
    return len({find(i) for i in range(n)})


def main():
    pools = json.loads((HERE / "fixtures.json").read_text())["pools"]
    for p in pools:
        p["S"] = sims(p)
        p["kept_rate"] = sum(v["kept"] for v in p["variants"]) / len(p["variants"])
        p["sim_max"] = max(p["S"][i][j] for i in range(6) for j in range(i + 1, 6))
        p["diversity"] = sum(p["S"][i][j] for i in range(6) for j in range(i + 1, 6)) / 15

    rows = []
    for t in [round(0.55 + 0.05 * k, 2) for k in range(8)]:  # 0.55 .. 0.90
        d = {p["id"]: distinct(p["S"], t) for p in pools}
        hit = sum(1 for p in pools if (d[p["id"]] == 6) == (p["kind"] == "honest"))
        mae = sum(abs(d[p["id"]] / 6 - p["kept_rate"]) for p in pools) / len(pools)
        # margin: smallest |sim - t| over the padding pairs that must be joined and the honest
        # pairs that must not be, i.e. how far the fixtures are from flipping at this t
        margin = min(min(abs(p["sim_max"] - t) for p in pools),
                     min(abs(min(p["S"][v["restates"] - 1][i] for i, v in enumerate(p["variants"])
                                if v.get("restates")) - t)
                         for p in pools if p["kind"] == "padded"))
        rows.append({"t": t, "correct": hit, "mae": round(mae, 3), "margin": round(margin, 3)})

    best = max((r for r in rows if r["correct"] == len(pools)), key=lambda r: r["margin"], default=None)
    out = {
        "n_pools": len(pools),
        "method": "emb" if M.emb_ready() else "unavailable",
        "sweep": rows,
        "chosen_t": best and best["t"],
        "pools": [{"id": p["id"], "kind": p["kind"], "kept_rate": round(p["kept_rate"], 3),
                   "flexibility": len({v["operator"] for v in p["variants"]}),
                   "sim_max": round(p["sim_max"], 3), "diversity": round(p["diversity"], 3),
                   "restatement_sims": [round(p["S"][v["restates"] - 1][i], 3)
                                        for i, v in enumerate(p["variants"]) if v.get("restates")],
                   "distinct_at_chosen": None} for p in pools],
    }
    if best:
        d = {p["id"]: distinct(p["S"], best["t"]) for p in pools}
        for row in out["pools"]:
            row["distinct_at_chosen"] = d[row["id"]]
    text = json.dumps(out, indent=2)
    if "--json" in sys.argv:
        print(text)
        return 0
    print(f"pools {out['n_pools']}  method {out['method']}")
    print(f"{'pool':12} {'kind':7} {'kept':>5} {'flex':>4} {'maxsim':>6} {'div':>5} "
          f"{'restatement sims':>22} {'distinct':>8}")
    for r in out["pools"]:
        print(f"{r['id']:12} {r['kind']:7} {r['kept_rate']:5.2f} {r['flexibility']:4d} "
              f"{r['sim_max']:6.3f} {r['diversity']:5.3f} "
              f"{str(r['restatement_sims']):>22} {str(r['distinct_at_chosen']):>8}")
    print(f"\n{'t':>4} {'correct':>7} {'mae':>5} {'margin':>6}")
    for r in rows:
        flag = "  <- chosen" if best and r["t"] == best["t"] else ""
        print(f"{r['t']:4.2f} {r['correct']:7d} {r['mae']:5.3f} {r['margin']:6.3f}{flag}")
    return 0 if best else 1


if __name__ == "__main__":
    sys.exit(main())
