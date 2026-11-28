#!/usr/bin/env python3
"""Independent blind judge for the instrument check: can Laya replace a paid reader?

Two jobs, both free (local 421M encoder, CPU):

  1. on/off-topic gate — 13 labelled items (7 on-topic mechanisms, 6 off-topic controls, plus the
     default). Accuracy here decides whether the creativity skill may gate relevance with a judge
     instead of the unreachable 0.35 cosine target.
  2. originality judge — 7 A/B pairs (paraphrase vs mechanism variant) asked in BOTH orders, so
     position bias is measured rather than assumed.

    laya/.venv/bin/python research/creative-days/2026-11-23/judge.py > results/judge.json
"""
import importlib.util
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGENT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("ins", HERE / "instrument.py")
ins = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ins)

import laya  # noqa: E402

agent = laya.Agent("convaiinnovations/laya")

TOPIC_Q = {
    "ontopic": {
        "type": "noul",
        "instructions": ("Is the variant a plausible mechanism for solving the problem, or an "
                         "unrelated idea from another domain?"),
        "criteria": {"true": "a mechanism that addresses the problem",
                     "false": "unrelated to the problem"},
        "labels": {"false": "off-topic", "true": "on-topic"},
    }
}

ORIG_Q = {
    "more": {
        "type": "choice",
        "instructions": ("Which variant departs further from the default by changing the mechanism, "
                         "while still solving the same stated problem?"),
        "criteria": {"A": "the first variant changes the mechanism more",
                     "B": "the second variant changes the mechanism more"},
    }
}


def main():
    items = {"DEFAULT": ins.DEFAULT, **ins.ON_TOPIC, **ins.OFF_TOPIC}
    truth = {k: 1 for k in ["DEFAULT", *ins.ON_TOPIC]}
    truth.update({k: 0 for k in ins.OFF_TOPIC})
    states = [{"problem": ins.PROBLEM, "variant": t} for t in items.values()]
    res = agent.predict_batch(states, TOPIC_Q, batch_size=0, sort_by_length=True)
    topic = []
    for name, r in zip(items, res):
        a = r["answers"]["ontopic"]
        p = float(a.get("noul") or 0.0)
        topic.append({"id": name, "want": truth[name], "p": round(p, 3),
                      "guess": int(p >= 0.5), "conf": round(float(a.get("confidence") or 0), 3)})
    acc = sum(1 for t in topic if t["guess"] == t["want"]) / len(topic)

    pairs = []
    order = list(ins.ON_TOPIC.items())
    random.Random(7).shuffle(order)
    for name, mech in order:
        for flip in (0, 1):
            a, b = (ins.PARAPHRASE["p1"], mech) if not flip else (mech, ins.PARAPHRASE["p1"])
            r = agent.predict({"problem": ins.PROBLEM, "default": ins.DEFAULT,
                               "A": a, "B": b}, ORIG_Q)
            c = r["answers"]["more"]
            pick = c.get("choice")
            pairs.append({"variant": name, "flip": flip, "pick": pick,
                          "mechanism_wins": (pick == "A") if not flip else (pick == "B"),
                          "conf": round(float(c.get("confidence") or 0), 3),
                          "probs": c.get("probabilities")})

    by_variant = {}
    for p in pairs:
        by_variant.setdefault(p["variant"], []).append(p["mechanism_wins"])
    out = {
        "topic": {"acc": round(acc, 3), "items": topic},
        "pairs": pairs,
        "order_consistency": sum(1 for v in by_variant.values() if len(set(v)) == 1) / len(by_variant),
        "mechanism_wins_all_orders": sum(1 for v in by_variant.values() if all(v)),
        "mechanism_wins_any": sum(1 for v in by_variant.values() if any(v)),
        "n_variants": len(by_variant),
    }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
