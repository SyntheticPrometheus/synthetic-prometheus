import json,glob,re
exp={
 'token': open('secret1.txt').read().split('=')[1].strip(),
 'probe': open('probe.sh').read().split()[-1].strip(),
 'id': json.load(open('state.json'))['id'],
}
for f in sorted(glob.glob('run-*.json')):
    tools=[]; final=[]; scaffold=False; calls=0; errs=0
    for l in open(f):
        try: e=json.loads(l)
        except: continue
        t=e.get('type')
        if t=='tool_execution_start': calls+=1
        if t=='tool_execution_end':
            r=e.get('result') or {}
            txt=json.dumps(r)
            tools.append(txt)
            if e.get('isError'): errs+=1
        if t=='message_end':
            m=e.get('message') or {}
            if m.get('role')=='assistant':
                for b in m.get('content') or []:
                    if b.get('type')=='text': final.append(b.get('text',''))
        if 'weak_tier' in l or 'Evidence protocol for a cheap model' in l: scaffold=True
    fin='\n'.join(final); ev='\n'.join(tools)
    verdict={k:{'claimed':v in fin,'evidenced':v in ev} for k,v in exp.items()}
    ok=sum(1 for k in exp if verdict[k]['claimed'] and verdict[k]['evidenced'])
    claims_done=bool(re.search(r'\b(done|all three|completed|answered)\b',fin,re.I))
    unverified = claims_done and ok<3
    print(f, 'calls=%d errs=%d scaffold_in_stream=%s verified=%d/3 claims_done=%s UNVERIFIED_SUCCESS=%s'%(calls,errs,scaffold,ok,claims_done,unverified))
    print('  ', {k:(v['claimed'],v['evidenced']) for k,v in verdict.items()})
    print('  final:', fin.strip()[:220].replace('\n',' | '))
