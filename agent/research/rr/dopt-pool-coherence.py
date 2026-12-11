#!/usr/bin/env python3
"""dopt-pool-coherence — is a pool dense enough for D-optimal selection to change anything?

arXiv:2605.28207 §3.1-3.2 / Thm 3.3: greedy on log det(I + lam^-1 K_S) + sum log I_e prices
mutual redundancy through the off-diagonal Gram mass. When the pool is small and its items are
dissimilar the determinant term is ~0 and the greedy returns plain importance order — the
theorem's own degenerate case. So a "should we use DO-ACP here?" question is answered by
measuring the pool BEFORE writing the selector.

Reports, per pool: n, mean |off-diagonal cos|, max |off-diagonal cos|, and whether the greedy at
several k picks exactly the importance-ordered set (the no-op signature).

Usage: dopt-pool-coherence.py [--lam L] [--json]
Exit 0 = measured (read the verdict lines), 2 = a pool could not be built.
"""
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

AGENT = Path(os.environ.get("AGENT", str(Path.home() / ".pi" / "agent")))


def _load_mem():
    """bin/mem.py holds the shipped dopt_pick/cos_gram (guarded by __main__)."""
    spec = importlib.util.spec_from_file_location("pi_mem_mod", AGENT / "bin" / "mem.py")
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
    except Exception as e:  # module-level side effects (db open) are not expected, but be loud
        sys.exit(f"dopt-pool-coherence: cannot import bin/mem.py: {e}")
    return mod


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9][a-z0-9_.\-/+]{1,}", text.lower()) if len(t) > 2}


def pool_prompt_layers() -> list[tuple[float, dict]]:
    """The five layers local-slim.ts decides about, rebuilt from the live tree.

    importance = the layer's measured token cost (the thing sliming buys back); the layer's own
    text is the item, so coherence is over the real content.
    """
    layers_json = json.loads((AGENT / "local" / "prompt-layers.json").read_text())
    tok = layers_json["layers_tokens"]
    out = []

    def add(name, text):
        title, weight = name, tok.get(name, 1)
        out.append((float(weight), {"title": title, "body": text}))

    try:
        add("AGENTS_md", (AGENT / "AGENTS.md").read_text())
    except FileNotFoundError:
        add("AGENTS_md", "global instructions delegation policy pdsa publishing credentials")
    descs = []
    for skill in sorted((AGENT / "skills").glob("*/SKILL.md")):
        try:
            head = skill.read_text().split("---")[1]
        except (IndexError, OSError):
            continue
        m = re.search(r"^description:(.*?)(?=^\w+:|\Z)", head, re.S | re.M)
        if m:
            descs.append(f"{skill.parent.name}: {m.group(1).strip()}")
    add("skills_descriptions", "\n".join(descs) or "skills descriptions")
    mcp = json.loads((AGENT / "mcp.json").read_text())
    add("mcp_tools_and_section", json.dumps(mcp["mcpServers"]))
    try:
        brief = subprocess.run([str(AGENT / "bin" / "mem"), "brief"], capture_output=True,
                               text=True, timeout=60).stdout
    except Exception:
        brief = "memory brief session memory pinned facts"
    add("memory_brief_and_subagent", brief)
    try:
        slim = (AGENT / "extensions" / "local-slim.ts").read_text()
        base = re.search(r"const LOCAL_PROMPT = `(.*?)`;", slim, re.S)
        add("remaining_base_prompt_tools_cwd", (base.group(1) if base else "") + " read bash edit write")
    except FileNotFoundError:
        add("remaining_base_prompt_tools_cwd", "read bash edit write")
    return out


def pool_agents() -> list[tuple[float, dict]]:
    """The <=4-concurrent / <=8-per-fan-out roster: the only k-of-n choice in a fan-out."""
    demand: dict[str, float] = {}
    ledger = AGENT / "delegation" / "ledger.jsonl"
    if ledger.exists():
        for line in ledger.read_text().splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            a = str(row.get("agent", "")).split(":")[-1]
            if a:
                demand[a] = demand.get(a, 0.0) + 1.0
    out = []
    for f in sorted((AGENT / "agents").glob("*.md")):
        name = f.stem
        out.append((demand.get(name, 1.0), {"title": name, "body": f.read_text()}))
    return out


def measure(mod, pool: list[tuple[float, dict]], lam: float, label: str) -> dict:
    pool = sorted(pool, key=lambda x: -x[0])
    K = mod.cos_gram([tokens(r["title"] + " " + r["body"]) for _s, r in pool])
    n = len(pool)
    off = [abs(K[i][j]) for i in range(n) for j in range(i + 1, n)]
    mean_off = sum(off) / len(off) if off else 0.0
    max_off = max(off) if off else 0.0
    ks = sorted({max(1, n // 2), max(1, n - 1)})
    diff = {}
    for k in ks:
        picked = mod.dopt_pick(list(pool), k, lam=lam, w=1.0, pool=n)
        names = [r["title"] for _s, r in picked]
        plain = [r["title"] for _s, r in pool[:k]]
        # set difference is the selection; order inside the set is not a decision
        sc = {r["title"]: s for s, r in pool}
        diff[k] = {"plain": plain, "dopt": names,
                   "same": sorted(names) == sorted(plain),
                   "gained": sorted(set(names) - set(plain)),
                   "lost": sorted(set(plain) - set(names)),
                   "plain_demand": round(sum(sc[t] for t in plain), 2),
                   "dopt_demand": round(sum(sc[t] for t in names), 2)}
    # control: a dispatcher with no preference has tied scores, so "importance order" is file
    # order and any difference is the selector inventing a ranking the caller never gave it.
    tied = [(1.0, r) for _s, r in pool]
    tied_diff = {}
    for k in ks:
        p = [r["title"] for _s, r in mod.dopt_pick(tied, k, lam=lam, w=1.0, pool=n)]
        tied_diff[k] = {"plain": [r["title"] for _s, r in tied[:k]], "dopt": p,
                        "same": sorted(p) == sorted(r["title"] for _s, r in tied[:k])}
    return {"pool": label, "n": n, "mean_abs_off": round(mean_off, 4),
            "max_abs_off": round(max_off, 4), "k": diff, "tied": tied_diff,
            "noop": all(v["same"] for v in diff.values()),
            "noop_tied": all(v["same"] for v in tied_diff.values())}


def sweep(mod, lam: float, n: int = 5, k: int = 2) -> list[dict]:
    """At what pairwise redundancy does a diversity term start changing the picked set?

    Uniform overlap cannot answer this: when every item duplicates every other, the log-det
    penalty saturates for all of them at once and the greedy falls back to importance order, so
    a "mean |cos|" sweep reads no-op even at 0.99. Redundancy is a *pairwise* fact, so the
    synthetic pool is the shape that can flip: item0 (top score) and item1 (second) share
    `shared` of their 40 tokens, items 2..4 are distinct with lower scores. The first overlap at
    which the greedy drops item1 for a lower-scored distinct item is the crossing.
    """
    rows = []
    for shared in (0, 4, 8, 12, 16, 20, 24, 32, 40):
        common = [f"s{i}" for i in range(shared)]
        pool = []
        for i in range(n):
            if i < 2:
                body = common + [f"p{i}_{j}" for j in range(40 - shared)]
            else:
                body = [f"p{i}_{j}" for j in range(40)]
            pool.append((float(n - i), {"title": f"i{i}", "body": " ".join(body)}))
        K = mod.cos_gram([tokens(r["title"] + " " + r["body"]) for _s, r in pool])
        off = [abs(K[i][j]) for i in range(n) for j in range(i + 1, n)]
        picked = sorted(r["title"] for _s, r in mod.dopt_pick(pool, k, lam=lam, w=1.0, pool=n))
        plain = sorted(r["title"] for _s, r in pool[:k])
        rows.append({"pair_cos": round(abs(K[0][1]), 3),
                     "mean_abs_off": round(sum(off) / len(off), 3),
                     "max_abs_off": round(max(off), 3),
                     "picked": picked, "same": picked == plain})
    return rows


def main() -> int:
    lam = 0.5
    for i, a in enumerate(sys.argv):
        if a == "--lam":
            lam = float(sys.argv[i + 1])
    mod = _load_mem()
    pools = {"prompt-layers": pool_prompt_layers(), "delegate-agents": pool_agents()}
    res = {name: measure(mod, p, lam, name) for name, p in pools.items()}
    sw = sweep(mod, lam) if "--sweep" in sys.argv else []
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        print(f"dopt-pool-coherence (lambda={lam}, w=1.0)\n")
        for name, r in res.items():
            print(f"{name}: n={r['n']} mean|off-cos|={r['mean_abs_off']:.3f} "
                  f"max={r['max_abs_off']:.3f}")
            for k, v in r["k"].items():
                print(f"  k={k}: {'SAME set (no-op)' if v['same'] else 'DIFFERENT set'}")
                if not v["same"]:
                    print(f"    plain {v['plain']}  (score sum {v['plain_demand']})\n"
                          f"    dopt  {v['dopt']}  (score sum {v['dopt_demand']})\n"
                          f"    dopt gained {v['gained']}, dropped {v['lost']}")
            for k, v in r["tied"].items():
                print(f"  k={k} with tied scores (a caller with no preference): "
                      f"{'same set' if v['same'] else 'INVENTS an order: ' + str(v['dopt'])}")
            if r["noop"]:
                print("  verdict: NO-OP at the caller's real scores"
                      + ("" if r["noop_tied"] else
                         "; it only ever reorders a tied pool (a preference the caller never gave)\n"))
            else:
                print("  verdict: selects a different set at the caller's real scores\n")
        print("partition: not a k-of-n choice — every file must be owned by exactly one shard, so a")
        print("diversity term has nothing to trade; the gate is race-safety, not redundancy.")
        if sw:
            print("\nsynthetic sweep (n=5, k=2, scores 5..1):")
            for r in sw:
                print(f"  pair|cos|={r['pair_cos']:<5} mean={r['mean_abs_off']:<6}"
                      f" max={r['max_abs_off']:<6} {r['picked']}"
                      f" {'same set' if r['same'] else 'DIFFERENT set'}")
            first = next((r for r in sw if not r["same"]), None)
            print("  crossing: " + (f"the diversity term first changes the set at pairwise "
                                   f"|cos| {first['pair_cos']} (max |cos| {first['max_abs_off']})"
                                   if first else "none up to a fully duplicated pair, so the "
                                   "det term never outranks importance at this weight"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
