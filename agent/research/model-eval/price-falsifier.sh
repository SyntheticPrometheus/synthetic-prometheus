#!/bin/sh
# exits 0 (decision falsified / worth re-evaluating) when hy4-flash's output
# price is at or below the current default's, i.e. the reason not to switch is gone.
set -e
KEY=$(jq -r '.openrouter.key' "$HOME/.pi/agent/auth.json")
d=$(curl -s https://openrouter.ai/api/v1/models)
def=$(echo "$d" | jq -r '."data"[] | select(.id=="deepseek/deepseek-v4.1-flash-1017") | .pricing.completion')
cand=$(echo "$d" | jq -r '."data"[] | select(.id=="tencent/hy4-flash") | .pricing.completion')
awk -v a="$cand" -v b="$def" 'BEGIN{exit !(a<=b)}'
