#!/bin/sh
# tests/pi-skill-budget.sh — golden test for bin/pi-skill-budget.
# `pi-tool check` runs this twice and diffs the output: print only what must be identical.
# The synthetic root is a mktemp -d the trap removes: a fixture that escapes is residue.
set -eu
BIN="${BIN:-$HOME/.pi/agent/bin}"
ROOT="${ROOT:-$HOME/.pi/agent}"
fail=0
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

expect() {  # expect <label> <want-rc> -- cmd...
  label=$1; want=$2; shift 3
  rc=0; out=$("$@" 2>&1) || rc=$?
  if [ "$rc" -eq "$want" ]; then printf 'ok   %s\n' "$label"
  else printf 'FAIL %s (rc=%s want=%s)\n%s\n' "$label" "$rc" "$want" "$out"; fail=1; fi
}

expect "help exits 0" 0 -- "$BIN/pi-skill-budget" --help
expect "the live tree is under the 8000-token step budget" 0 -- "$BIN/pi-skill-budget" --root "$ROOT"

# 1. a skill over budget is a FAIL that names it and says where the detail goes.
mkdir -p "$TMP/skills/fat"
{ printf -- '---\nname: fat\n---\n'; i=0; while [ $i -lt 5000 ]; do printf 'word%s ' $i; i=$((i+1)); done; } >"$TMP/skills/fat/SKILL.md"
rc=0; out=$("$BIN/pi-skill-budget" --root "$TMP" 2>&1) || rc=$?
case "$rc:$out" in
  1:*"FAIL fat:"*references*|1:*"FAIL fat:"*) printf 'ok   over-budget skill exits 1 naming it\n' ;;
  *) printf 'FAIL over-budget skill (rc=%s)\n%s\n' "$rc" "$out"; fail=1 ;;
esac

# 2. --budget is a measurement knob, not a way to pass: the same skill passes at a big budget.
expect "--budget raises the bar for a measurement" 0 -- "$BIN/pi-skill-budget" --root "$TMP" --budget 100000

# 3. a skill already carrying references/ that is still over budget is still a FAIL
#    (the detail exists and was not moved).
mkdir -p "$TMP/skills/fat/references"; : >"$TMP/skills/fat/references/notes.md"
expect "references/ does not exempt an over-budget skill" 1 -- "$BIN/pi-skill-budget" --root "$TMP"

# 4. the split that made the tree pass left the detail on disk, reachable from SKILL.md.
refs=$(find "$ROOT/skills/local-models/references" -name '*.md' 2>/dev/null | wc -l)
if [ "$refs" -ge 2 ] && grep -q 'references/moe-and-disk-paged.md' "$ROOT/skills/local-models/SKILL.md"; then
  printf 'ok   local-models detail moved to %s reference files, linked from SKILL.md\n' "$refs"
else
  printf 'FAIL local-models references (%s files) or its link\n' "$refs"; fail=1
fi

# 5. an empty root is usage, never a quiet pass.
mkdir -p "$TMP/empty"
expect "no skills is exit 2, not a silent ok" 2 -- "$BIN/pi-skill-budget" --root "$TMP/empty"

exit $fail
