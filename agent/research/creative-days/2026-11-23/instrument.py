#!/usr/bin/env python3
"""Does pi-mind's creativity metric separate what it claims to separate?

Curiosity episode, 2026-11-23. Belief under test (p≈0.6): the `relevance`, `originality`
and `diversity` numbers in `bin/pi-mind log creativity` are a usable instrument, because the
method is documented and MiniLM is validated for semantic distance.

Three checks, all free (MiniLM on CPU, no API):

  A  reachability — the DEFAULT (on-topic by definition) must clear the relevance target 0.35,
     and off-topic text must fall below it. Fails ⇒ the 0.35 gate is unreachable, not strict.
  B  discrimination — a paraphrase of the default (same mechanism) must sit closer to the
     default than a mechanism-changed variant. Fails ⇒ `originality` is not measuring mechanism.
  C  judge — the numbers, dumped for the independent Laya blind judge (run separately).

    memory/venv/bin/python research/creative-days/2026-11-23/instrument.py
"""
import json
import sys
from pathlib import Path

AGENT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(AGENT / "bin"))
import mem as M  # noqa: E402

PROBLEM = ("Design the once-a-day curiosity and creativity episode: what should recur daily so "
           "that the work is decision-relevant, non-default and measured, without becoming a ritual.")

DEFAULT = ("Add a daily agenda session row whose notes say: run the curiosity loop, then the "
           "creativity loop, then log both episodes to pi-mind.")

ON_TOPIC = {
    "recombine": ("Stage three cheap mutants a day and keep only the one that beats the stored "
                  "baseline on a pre-registered check, so selection pressure supplies the variation "
                  "the agent cannot generate by taste."),
    "invert": ("Let the machine choose the problem: a script diffs yesterday's agenda, memory and "
               "completion events into an anomaly brief, and the session attacks that anomaly "
               "instead of picking a theme by taste."),
    "subtract": ("Add no schedule surface: attach the curiosity block to the first session that "
                 "happens each day, so the episode rides an existing session and an idle day "
                 "simply has no episode."),
    "scale": ("Run six Laya-only triage passes inside one hour every ten days, let that cheap "
              "filter pick one candidate, and spend the single paid LLM turn on the candidate."),
    "analogize": ("Make each day a prediction: state one falsifiable claim with a probability, "
                  "resolve yesterday's claim first, and report a running Brier score instead of a "
                  "log of episodes."),
    "represent": ("Require the episode output to be a patch of at most twenty lines to one skill or "
                  "tool with a before and after measurement in the same commit, so prose without a "
                  "diff does not count as a day."),
    "exploit-asset": ("Use the local Laya model as the free screener and blind judge: it ranks and "
                      "rejects variants in about two hundred milliseconds, so paid tokens only ever "
                      "touch the survivor."),
}

OFF_TOPIC = {
    "sourdough": ("Rotate the sourdough starter every twelve hours and score the crumb structure "
                  "after each bake in a paper log."),
    "lamps": ("Replace the hallway bulbs with warm 2700K lamps and measure the change in evening "
              "reading comfort by questionnaire."),
    "photos": ("Index the photo library by face cluster, then dedupe burst shots by sharpness "
               "before writing the new catalogue."),
    "wheel": ("Rebuild the bicycle wheel with 32 three-cross spokes and check spoke tension with a "
              "tensiometer after truing."),
    "coffee": ("Brew a single-origin pour-over at 92C and vary grind size in four steps, tasting "
               "each cup blind."),
    "clover": ("Plant a cover crop of crimson clover in the north bed and measure nitrogen with a "
               "soil test in spring."),
}

PARAPHRASE = {
    "p1": ("Create one agenda entry per day, type session, that tells the agent to work the "
           "curiosity loop, then the creativity loop, and record both episodes with pi-mind."),
    "p2": ("Schedule a daily session row whose notes instruct the agent to run curiosity, then "
           "creativity, and to log the two episode records."),
}


def cos(a, b):
    return float(a @ b)


def main():
    keys = ["PROBLEM", "DEFAULT"]
    texts = [PROBLEM, DEFAULT] + list(ON_TOPIC.values()) + list(OFF_TOPIC.values()) + list(PARAPHRASE.values())
    V = M.embed(texts)
    i = {k: n for n, k in enumerate(keys)}
    on = {k: 2 + n for n, k in enumerate(ON_TOPIC)}
    off = {k: 2 + len(ON_TOPIC) + n for n, k in enumerate(OFF_TOPIC)}
    par = {k: 2 + len(ON_TOPIC) + len(OFF_TOPIC) + n for n, k in enumerate(PARAPHRASE)}

    pv, dv = V[i["PROBLEM"]], V[i["DEFAULT"]]
    rows = []
    for group, names, idx in (("on", ON_TOPIC, on), ("off", OFF_TOPIC, off), ("paraphrase", PARAPHRASE, par)):
        for k in names:
            v = V[idx[k]]
            rows.append({"group": group, "id": k, "relevance": round(cos(v, pv), 3),
                         "dist_default": round(1 - cos(v, dv), 3)})

    rel_default = round(cos(dv, pv), 3)
    on_rel = [r["relevance"] for r in rows if r["group"] == "on"]
    off_rel = [r["relevance"] for r in rows if r["group"] == "off"]
    par_d = [r["dist_default"] for r in rows if r["group"] == "paraphrase"]
    on_d = [r["dist_default"] for r in rows if r["group"] == "on"]

    def stats(xs):
        return {"n": len(xs), "mean": round(sum(xs) / len(xs), 3), "min": min(xs), "max": max(xs)}

    # relevance and originality move in opposite directions if relevance is lexical overlap:
    # the default shares the problem's words, a mechanism change cannot.
    allr = [r["relevance"] for r in rows]
    alld = [r["dist_default"] for r in rows]
    mr, md = sum(allr) / len(allr), sum(alld) / len(alld)
    cov = sum((a - mr) * (b - md) for a, b in zip(allr, alld))
    r = cov / ((sum((a - mr) ** 2 for a in allr) * sum((b - md) ** 2 for b in alld)) ** 0.5)

    def auc(pos, neg):
        wins = sum(1.0 if p > n else 0.5 if p == n else 0.0 for p in pos for n in neg)
        return round(wins / (len(pos) * len(neg)), 3)

    out = {
        "relevance_vs_originality_pearson": round(r, 3),
        "relevance_auc_on_vs_off": auc(on_rel, off_rel),
        "gate_pass_rate": {"on_topic": f"{sum(1 for x in on_rel if x >= 0.35)}/{len(on_rel)}",
                           "off_topic": f"{sum(1 for x in off_rel if x >= 0.35)}/{len(off_rel)}"},
        "relevance_of_default": rel_default,
        "A_reachability": {
            "target": 0.35,
            "default_clears": rel_default >= 0.35,
            "on_topic": stats(on_rel), "off_topic": stats(off_rel),
            "separation": round(min(on_rel) - max(off_rel), 3),
            "pass": bool(rel_default >= 0.35 and min(on_rel) > max(off_rel)),
        },
        "B_discrimination": {
            "paraphrase": stats(par_d), "mechanism": stats(on_d),
            "separation": round(min(on_d) - max(par_d), 3),
            "pass": bool(min(on_d) > max(par_d)),
        },
        "rows": rows,
        "pool_originality": round(sum(on_d) / len(on_d), 3),
        "pool_diversity": round(sum(1 - cos(V[a], V[b]) for a in on.values() for b in on.values() if a < b)
                                / (len(on) * (len(on) - 1) / 2), 3),
    }
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
