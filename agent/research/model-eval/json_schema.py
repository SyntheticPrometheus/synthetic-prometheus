import json,os,time,urllib.request
K=json.load(open(os.path.expanduser("~/.pi/agent/auth.json")))["openrouter"]["key"]
API="https://openrouter.ai/api/v1/chat/completions"
schema={"name":"verdict","strict":True,"schema":{"type":"object","properties":{
 "verdict":{"type":"string","enum":["keep","switch"]},
 "price_ratio":{"type":"number"},
 "reason":{"type":"string"}},"required":["verdict","price_ratio","reason"],"additionalProperties":False}}
prompt=("Price sheet: default model $0.02/M input, $0.20/M output. Candidate $0.07/M input, "
 "$0.281/M output. Return the verdict object: verdict, output-price ratio candidate/default "
 "rounded to 2 decimals, and a one-sentence reason.")
for m in ["deepseek/deepseek-v4.1-flash-1017","tencent/hy4-flash"]:
    ok=0
    for i in range(3):
        body={"model":m,"messages":[{"role":"user","content":prompt}],"max_tokens":200,
              "response_format":{"type":"json_schema","json_schema":schema}}
        r=urllib.request.Request(API,data=json.dumps(body).encode(),
            headers={"Authorization":f"Bearer {K}","Content-Type":"application/json"})
        try:
            d=json.loads(urllib.request.urlopen(r,timeout=120).read())
            txt=d["choices"][0]["message"]["content"]
            o=json.loads(txt); ok+= isinstance(o.get("price_ratio"),(int,float)) and o.get("verdict") in ("keep","switch")
        except Exception as e:
            txt=str(e)[:60]
        print(m,i,"->",txt if len(str(txt))<160 else str(txt)[:160])
    print("SCHEMA_OK",m,ok,"/3")
