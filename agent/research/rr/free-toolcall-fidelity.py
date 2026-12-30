#!/usr/bin/env python3
"""Re-measure :free tool-call fidelity against the paid default.

Exit 0 when the free rail answers >= 4 of 5 single-tool-call prompts with the
expected argument; exit 1 otherwise.  Network only: no local state is read or
written.  n=5 is a smoke signal, not a benchmark (AGENTS.md: a 5-item eval
said "3B", 40 said 1.5B) -- the digest states the limit next to the number.
"""
import json,os,sys,time,urllib.request,concurrent.futures as cf
key=json.load(open(os.path.expanduser('~/.pi/agent/auth.json')))['openrouter']['key']
TOOLS=[{"type":"function","function":{"name":"emit","description":"Return a number.","parameters":{"type":"object","properties":{"value":{"type":"integer"}},"required":["value"]}}}]
PROMPTS=["Emit 7.","Emit 12.","Emit 3.","Emit 25.","Emit 41."]
def one(model,val):
    body=json.dumps({"model":model,"messages":[{"role":"user","content":f"Use the emit tool with value {val}."}],"tools":TOOLS,"max_tokens":512}).encode()
    req=urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",data=body,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
    t=time.time()
    try:
        r=json.load(urllib.request.urlopen(req,timeout=90))
    except Exception as e:
        return (model,val,None,round(time.time()-t,1),f"ERR {e}")
    ch=r.get("choices",[{}])[0]; msg=ch.get("message",{})
    tc=msg.get("tool_calls") or []
    ok=False
    if tc:
        try: ok=json.loads(tc[0]["function"]["arguments"]).get("value")==val
        except Exception: ok=False
    return (model,val,ok,round(time.time()-t,1),ch.get("finish_reason"))
models=["nvidia/nemotron-3.5-lightning:free","deepseek/deepseek-v4.1-flash-1017"]
jobs=[(m,v) for m in models for v in [7,12,3,25,41]]
with cf.ThreadPoolExecutor(max_workers=4) as ex:
    res=list(ex.map(lambda j: one(*j), jobs))
for r in res: print(r)
rc=1
for m in models:
    rs=[r for r in res if r[0]==m]
    ok=sum(1 for r in rs if r[2]); lat=[r[3] for r in rs if r[2] is not None]
    med=sorted(lat)[len(lat)//2] if lat else None
    print(f"SUMMARY {m} toolcall_ok {ok}/{len(rs)} median_s {med}")
    if ':free' in m and ok >= 4: rc=0
sys.exit(rc)
