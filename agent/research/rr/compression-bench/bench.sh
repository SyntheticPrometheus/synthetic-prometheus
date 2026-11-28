#!/usr/bin/env bash
# Reproduce research/rr/compression-2026.md "measured on our bytes".
# Corpus is copied to /tmp/comp so nothing under ~/.pi/agent is touched.
set -euo pipefail
AG=${AG:-$HOME/.pi/agent}
D=${D:-/tmp/comp}
mkdir -p "$D"; cd "$D"

python3 - "$AG" <<'PY'
import glob,os,sys
ag=sys.argv[1]
files=sorted(glob.glob(ag+'/sessions/**/*.jsonl',recursive=True))
tot=0; sel=[]
for f in files:
    sel.append(f); tot+=os.path.getsize(f)
    if tot>48*1024*1024: break
open('/tmp/comp/sessions.bin','wb').write(b''.join(open(f,'rb').read() for f in sel))
PY
cp "$AG/memory/memory.db" ./memory.db
cat "$AG"/memory/journal/* > journal.bin
cat "$AG"/research/.litwalk-cache/* "$AG"/research/.arxiv-cache/* > research.bin 2>/dev/null || true
head -c 67108864 sessions.bin > sessions64.bin

gcc -O2 -o raseek raseek.c -llz4 -lzstd
for c in journal.bin memory.db research.bin sessions64.bin; do ./raseek "$c"; done

python3 - <<'PY'
import subprocess,time,os,json
rows=[]
for f in ["journal.bin","memory.db","research.bin","sessions64.bin"]:
    s=os.path.getsize(f)
    for c,lev in [("zstd","-3"),("zstd","-19"),("lz4","-1"),("lz4","-12")]:
        o="/tmp/comp/out."+("zst" if c=="zstd" else "lz4")
        cmd=[c,lev,"-f","-q",f,"-o",o] if c=="zstd" else [c,lev,"-f","-q",f,o]
        t=time.monotonic(); subprocess.run(cmd,check=True,capture_output=True); ct=time.monotonic()-t
        cs=os.path.getsize(o)
        d=[c,"-d","-f","-q",o,"-o","/dev/null"] if c=="zstd" else [c,"-d","-f","-q",o,"/dev/null"]
        t=time.monotonic(); subprocess.run(d,check=True,capture_output=True); dt=time.monotonic()-t
        rows.append(dict(file=f,codec=c+lev,bytes=s,csize=cs,ratio=round(s/cs,2),
                         cMBs=round(s/ct/1e6,1),dMBs=round(s/dt/1e6,1)))
        print(rows[-1],flush=True)
json.dump(rows,open("/tmp/comp/codec.json","w"),indent=1)
PY
