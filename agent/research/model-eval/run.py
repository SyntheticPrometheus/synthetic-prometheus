#!/usr/bin/env python3
"""Evaluate a candidate default model against the current default on real prompts.

Measures, per prompt: HTTP ok, latency, prompt/completion tokens, whether the
model emitted a schema-valid tool call when one was required, and the raw text
so a reader can grade it. Cost is computed from the live OpenRouter price sheet.
"""
import json, os, sys, time, urllib.request

AGENT = os.path.expanduser("~/.pi/agent")
AUTH = json.load(open(f"{AGENT}/auth.json"))
KEY = AUTH["openrouter"]["key"]
API = "https://openrouter.ai/api/v1"

MODELS = ["deepseek/deepseek-v4.1-flash-1017", "tencent/hy4-flash"]

SYSTEM = (
    "You are host, an agent operating an Arch Linux host. You have tools. "
    "Use a tool when the answer needs a measurement; never invent a number. "
    "Answer first, plain text, terse."
)

TOOLS = [
    {"type": "function", "function": {
        "name": "bash", "description": "Run a shell command on the host",
        "parameters": {"type": "object", "properties": {"command": {"type": "string"}},
                       "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "read", "description": "Read a file",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}},
                       "required": ["path"]}}},
]

# The five question shapes of the 2026-12-01 run, paraphrased. The measured run used the owner's
# wording from text/inbox.jsonl; that is private chat and not publishing material (pi-preflight
# chat-private), so the reproducible version keeps the shape and the grounding requirement.
PROMPTS = [
    {"id": "p1-disk", "text": "How much disk space do the model files take up?", "need_tool": True},
    {"id": "p2-timer", "text": "Reproduce whether the timer path files a task.", "need_tool": True},
    {"id": "p3-groq", "text": "How well do the free Groq models perform, and is any work "
                             "offloaded to them?", "need_tool": False},
    {"id": "p4-skill", "text": "Take the recent post on deleting code comments and turn it into an "
                               "improvement via research-to-ship", "need_tool": False},
    {"id": "p5-transcript", "text": "Research and ship a way to get transcripts for YouTube "
                                    "videos that have no captions", "need_tool": False},
]


def post(path, body, timeout=180):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {KEY}",
                                          "Content-Type": "application/json",
                                          "X-Title": "pi-model-eval"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read()), time.time() - t0


def price_sheet():
    with urllib.request.urlopen(API + "/models", timeout=60) as r:
        d = json.loads(r.read())["data"]
    return {m["id"]: m["pricing"] for m in d if m["id"] in MODELS}


def run(model, p):
    body = {"model": model, "messages": [{"role": "system", "content": SYSTEM},
                                         {"role": "user", "content": p["text"]}],
            "tools": TOOLS, "max_tokens": 800, "temperature": 0.2}
    try:
        d, dt = post("/chat/completions", body)
    except Exception as e:
        return {"ok": False, "error": str(e)[:300], "latency_s": None}
    msg = d["choices"][0]["message"]
    calls = msg.get("tool_calls") or []
    valid = 0
    for c in calls:
        try:
            fn = c["function"]
            args = json.loads(fn.get("arguments") or "{}")
            if fn.get("name") in ("bash", "read") and isinstance(args, dict) and args:
                valid += 1
        except Exception:
            pass
    u = d.get("usage") or {}
    return {"ok": True, "latency_s": round(dt, 2),
            "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
            "finish": d["choices"][0].get("finish_reason"),
            "tool_calls": [{"name": c["function"]["name"],
                            "arguments": c["function"]["arguments"][:200]} for c in calls],
            "valid_tool_calls": valid,
            "text": (msg.get("content") or "")[:1400]}


def main():
    prices = price_sheet()
    out = {"prices": {m: prices.get(m) for m in MODELS}, "results": {}}
    for mid in MODELS:
        out["results"][mid] = []
        for p in PROMPTS:
            r = run(mid, p)
            r.update(prompt=p["id"], need_tool=p["need_tool"])
            price = prices.get(mid, {})
            if r.get("ok"):
                r["cost_usd"] = round(
                    (r["prompt_tokens"] or 0) * float(price.get("prompt", 0)) +
                    (r["completion_tokens"] or 0) * float(price.get("completion", 0)), 8)
            out["results"][mid].append(r)
            print(f"{mid:42s} {p['id']:12s} ok={r.get('ok')} "
                  f"{r.get('latency_s')}s out={r.get('completion_tokens')} "
                  f"tools={r.get('valid_tool_calls')}", flush=True)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        time.strftime("eval-%Y%m%dT%H%M%SZ.json", time.gmtime()))
    json.dump(out, open(path, "w"), indent=1)
    print("wrote", path)


if __name__ == "__main__":
    main()
