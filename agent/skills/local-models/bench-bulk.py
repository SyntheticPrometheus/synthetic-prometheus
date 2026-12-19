#!/usr/bin/env python3
"""Bench cloud models on the local-batch task set (task #589).

The prompt is bin/local-batch's own: the canonical option list, "reply with the label only", temp 0,
and local-batch's norm() rule for reading the answer, so a model that scores here is one that would
actually land labels through --choice. Graders are exact-label, raw outputs kept in bulk-bench.json.

  python3 bench-bulk.py                    # both models, 40 items
  python3 bench-bulk.py --models a,b
"""
import argparse, concurrent.futures as cf, json, os, statistics, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
AUTH = os.path.join(HERE, "..", "..", "auth.json")
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
try:
    from core.ocall import log as _ocall          # off-transcript spend ledger (burn/calls.jsonl)
except Exception:                                # noqa: BLE001  the ledger is never load-bearing
    def _ocall(*a, **k):
        return None
SYS = "Label the item with exactly one of: {opts}. Reply with the label only."
LABELS = ["bug", "feature", "docs", "chore"]
MODELS = ["google/gemma-4-26b-a4b-it:free", "deepseek/deepseek-v4.1-flash-1017"]
# USD per token (OpenRouter pricing, 2026-12-10). The :free rail is $0 by construction.
PRICE = {"google/gemma-4-26b-a4b-it:free": (0.0, 0.0),
         "google/gemma-4-26b-a4b-it": (0.0000000675, 0.0000002025),
         "deepseek/deepseek-v4.1-flash-1017": (0.000000026, 0.00000026)}


def key():
    return json.load(open(AUTH))["openrouter"]["key"]


def norm(ans, allowed):
    """local-batch's rule: exact token wins, else the first allowed label as a substring."""
    low = (ans or "").strip().lower()
    for lab in allowed:
        if low == lab or low.strip(".\"'` ") == lab:
            return lab
    for lab in allowed:
        if lab in low:
            return lab
    return None


def ask(model, text, allowed, timeout=180, tries=4):
    body = json.dumps({"model": model, "temperature": 0, "max_tokens": 64,
                       "messages": [{"role": "system", "content": SYS.format(opts=", ".join(allowed))},
                                    {"role": "user", "content": text}]}).encode()
    t0 = time.time()
    raw = None
    for attempt in range(tries):
        req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                     headers={"content-type": "application/json",
                                              "authorization": "Bearer " + key()})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            # A :free rail 429s under concurrency; back off and retry rather than score it 0.
            if e.code not in (429, 502, 503) or attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))
    dt = time.time() - t0
    msg = out["choices"][0]["message"]
    raw = (msg.get("content") or msg.get("reasoning_content") or "").strip()
    u = out.get("usage") or {}
    _ocall("skills/local-models/bench-bulk.py", model, u, out.get("id"))
    return raw, dt, u.get("prompt_tokens", 0), u.get("completion_tokens", 0)


def run(model, items, workers):
    def one(it):
        try:
            raw, dt, pt, ct = ask(model, it["text"], LABELS)
            got = norm(raw, LABELS)
            return {"id": it["id"], "text": it["text"], "want": it["want"], "raw": raw,
                    "got": got, "ok": got == it["want"], "secs": round(dt, 2),
                    "prompt_tokens": pt, "completion_tokens": ct, "error": None}
        except Exception as e:
            return {"id": it["id"], "text": it["text"], "want": it["want"], "raw": "",
                    "got": None, "ok": False, "secs": None, "prompt_tokens": 0,
                    "completion_tokens": 0, "error": f"{type(e).__name__}: {e}"[:200]}
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(one, items))
    rows.sort(key=lambda r: int(r["id"]))
    return rows


def summarise(model, rows):
    ok = sum(1 for r in rows if r["ok"])
    errs = sum(1 for r in rows if r["error"])
    lat = [r["secs"] for r in rows if r["secs"] is not None]
    pt = sum(r["prompt_tokens"] for r in rows)
    ct = sum(r["completion_tokens"] for r in rows)
    p = PRICE.get(model, (0.0, 0.0))
    return {"model": model, "correct": ok, "n": len(rows), "errors": errs,
            "accuracy": round(ok / len(rows), 3) if rows else 0.0,
            "mean_secs": round(statistics.mean(lat), 2) if lat else None,
            "max_secs": round(max(lat), 2) if lat else None,
            "prompt_tokens": pt, "completion_tokens": ct,
            "cost_usd": round(pt * p[0] + ct * p[1], 6)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--items", default=os.path.join(HERE, "items-labelled.jsonl"))
    ap.add_argument("--out", default=os.path.join(HERE, "bulk-bench.json"))
    a = ap.parse_args()
    items = [json.loads(l) for l in open(a.items)]
    result = {"when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "items": a.items, "labels": LABELS, "system": SYS, "runs": {}}
    for model in [m for m in a.models.split(",") if m]:
        rows = run(model, items, a.workers)
        s = summarise(model, rows)
        result["runs"][model] = {"summary": s, "rows": rows}
        print("%-40s %2d/%d acc=%.3f errs=%d mean=%.2fs max=%.2fs $%.6f"
              % (model, s["correct"], s["n"], s["accuracy"], s["errors"],
                 s["mean_secs"] or 0, s["max_secs"] or 0, s["cost_usd"]), flush=True)
        miss = [r["id"] for r in rows if not r["ok"]]
        if miss:
            print("  missed:", ",".join(miss), flush=True)
    json.dump(result, open(a.out, "w"), indent=1)
    print("raw ->", a.out)


if __name__ == "__main__":
    sys.exit(main())
