#!/bin/bash
# exit 0 = the falsifier happened (deepseek beat gemma by >=2 at no higher cost)
python3 "$HOME/.pi/agent/skills/local-models/bench-bulk.py" \
  --models google/gemma-4-26b-a4b-it,deepseek/deepseek-v4.1-flash-1017 --workers 6 \
  --out /tmp/bulk-falsify.json >/dev/null 2>&1 || exit 1
python3 - <<'PY'
import json, sys
r = json.load(open('/tmp/bulk-falsify.json'))['runs']
g = [v['summary'] for k, v in r.items() if 'gemma' in k][0]
d = [v['summary'] for k, v in r.items() if 'deepseek' in k][0]
print('gemma', g['correct'], g['cost_usd'], '| deepseek', d['correct'], d['cost_usd'])
sys.exit(0 if d['correct'] - g['correct'] >= 2 and d['cost_usd'] <= g['cost_usd'] else 1)
PY
