#!/usr/bin/env bash
# pin: pi-slop counts the three deletable classes (dup/dead/orphan), says 0 on a clean tree,
# exits 2 on a missing path, and its baseline ratchet can shrink but not grow. Each assertion
# builds the condition it claims to catch, so a tool that always prints 0 fails here.
set -euo pipefail
cd "$(dirname "$0")/.."
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT

t="$d/tree"
mkdir -p "$t/bin" "$t/tests" "$t/agenda"
cat > "$t/bin/used" <<'SH'
#!/bin/sh
helper() { echo hi; }
helper
SH
printf 'tests/used.sh runs bin/used; used is named here twice on purpose\n' > "$t/tests/used.sh"
chmod +x "$t/bin/used"

out=$(bin/pi-slop "$t")
[ "$out" = "slop total=0 dup=0 dead=0 orphan=0" ] || {
  echo "FAIL: clean tree not clean"; printf '%s\n' "$out"; exit 1; }
echo "ok   a clean tree reports 0"

# dup: two identical non-trivial bodies under different names
body=$(printf 'x = 1\n%.0s' $(seq 1 60))
printf '%s\n' "$body" > "$t/tests/a.py"
printf '%s\n' "$body" > "$t/tests/b.py"
out=$(bin/pi-slop "$t")
printf '%s\n' "$out" | grep -q '^dup	tests/b.py	same body as tests/a.py$' || {
  echo "FAIL: a byte-identical copy was not reported"; printf '%s\n' "$out"; exit 1; }
echo "ok   a copied body is dup"
rm "$t/tests/b.py"

# a gitignored sealed experiment run is evidence, not a copy: falsify/ is skipped (task #648)
mkdir -p "$t/falsify/ordering/sealed" "$t/falsify/ordering/sealed-rerun"
printf '%s\n' "$body" > "$t/falsify/ordering/sealed/check-queue.py"
printf '%s\n' "$body" > "$t/falsify/ordering/sealed-rerun/check-queue.py"
out=$(bin/pi-slop "$t")
[ "$out" = "slop total=0 dup=0 dead=0 orphan=0" ] || {
  echo "FAIL: a sealed falsify copy was counted as slop"; printf '%s\n' "$out"; exit 1; }
rm -rf "$t/falsify"
echo "ok   a sealed falsify run is not a copy"

# dead: a definition named nowhere else, and a decorated one that must NOT be reported
printf 'def orphan_fn():\n    return 1\n\n@case("registered", 0)\ndef decorated_fn():\n    return 2\n' \
  > "$t/tests/dead.py"
out=$(bin/pi-slop "$t")
printf '%s\n' "$out" | grep -q '^dead	tests/dead.py	orphan_fn$' || {
  echo "FAIL: an unreferenced definition was not reported"; printf '%s\n' "$out"; exit 1; }
printf '%s\n' "$out" | grep -q 'decorated_fn' && {
  echo "FAIL: a decorator-registered definition was called dead"; exit 1; }
echo "ok   dead is the undecorated name only"
rm "$t/tests/dead.py"

# a decorator whose arguments span lines is still a decorator: reading the single line above the
# def made selfimprove/selftest_gate.py::_c_unreadable read as dead and blocked weekly-publish
# (task #816, 2026-12-10). The wrapped call must be reported and the wrapped def must not.
printf 'def plain_fn():\n    return 1\n\n@case("why", 1,\n      "text that continues")\ndef wrapped_fn():\n    return 2\n' \
  > "$t/tests/wrapped.py"
out=$(bin/pi-slop "$t")
printf '%s\n' "$out" | grep -q '^dead	tests/wrapped.py	plain_fn$' || {
  echo "FAIL: the undecorated twin was not reported"; printf '%s\n' "$out"; exit 1; }
printf '%s\n' "$out" | grep -q 'wrapped_fn' && {
  echo "FAIL: a multi-line decorator's def was called dead"; printf '%s\n' "$out"; exit 1; }
echo "ok   a multi-line decorator is not dead"
rm "$t/tests/wrapped.py"

# a sentence-final period is not a second token, and a unit file is a real reference
printf '#!/bin/sh\necho x\n' > "$t/bin/docd"
chmod +x "$t/bin/docd"
printf 'Run docd.\n' > "$t/tests/readme.md"
bin/pi-slop "$t" | grep -q '^orphan	bin/docd' && { echo "FAIL: sentence period made a false orphan"; exit 1; }
rm -f "$t/bin/docd" "$t/tests/readme.md"
echo "ok   a doc mention ending in a period counts"

# orphan: a bin/ tool nothing names
printf '#!/bin/sh\necho lonely\n' > "$t/bin/lonely"
chmod +x "$t/bin/lonely"
out=$(bin/pi-slop "$t")
printf '%s\n' "$out" | grep -q '^orphan	bin/lonely	named nowhere else$' || {
  echo "FAIL: an unnamed tool was not reported"; printf '%s\n' "$out"; exit 1; }
echo "ok   a tool named nowhere is orphan"
rm "$t/bin/lonely"

# the ratchet: may lower, may not raise, refuses grow with exit 1
printf 'def lone() -> None:\n    return None\n' > "$t/tests/lone.py"   # total is now 1
bl="$d/base.json"
printf '{"total": 0, "dup": 0, "dead": 0, "orphan": 0}\n' > "$bl"
if bin/pi-slop "$t" --update "$bl" > "$d/o" 2>&1; then
  echo "FAIL: baseline accepted a raise"; cat "$d/o"; exit 1
fi
grep -q 'refusing to raise baseline total 0 -> 1' "$d/o" || { echo "FAIL: wrong refusal"; cat "$d/o"; exit 1; }
echo "ok   a raise is refused"

# per-class: a dup rise is refused even when the total falls
printf '{"total": 2, "dup": 0, "dead": 2, "orphan": 0}\n' > "$bl"
printf 'a = 1\n%.0s' $(seq 1 60) > "$t/tests/c.py"
cp "$t/tests/c.py" "$t/tests/d.py"
rm "$t/tests/lone.py"
if bin/pi-slop "$t" --update "$bl" > "$d/o" 2>&1; then
  echo "FAIL: a per-class raise slipped through"; cat "$d/o"; exit 1
fi
grep -q 'refusing to raise baseline dup 0 -> 1' "$d/o" || { echo "FAIL: per-class refusal wrong"; cat "$d/o"; exit 1; }
rm "$t/tests/c.py" "$t/tests/d.py"
printf 'def lone() -> None:\n    return None\n' > "$t/tests/lone.py"
echo "ok   a per-class raise is refused"

# an unreadable baseline fails closed instead of being overwritten
printf '{}\n' > "$bl"
if bin/pi-slop "$t" --update "$bl" > "$d/o" 2>&1; then
  echo "FAIL: an empty baseline was overwritten"; cat "$d/o"; exit 1
fi
grep -q 'is not a baseline' "$d/o" || { echo "FAIL: empty baseline diagnosis"; cat "$d/o"; exit 1; }
echo "ok   an unreadable baseline fails closed"

printf '{"total": 99, "dup": 99, "dead": 99, "orphan": 99}\n' > "$bl"
bin/pi-slop "$t" --update "$bl" > /dev/null 2>&1 || { echo "FAIL: a lower total was refused"; exit 1; }
want=$(bin/pi-slop "$t" | tail -1 | sed 's/.*total=\([0-9]*\).*/\1/')
grep -q "\"total\": $want" "$bl" || { echo "FAIL: baseline not lowered to $want"; cat "$bl"; exit 1; }
echo "ok   a lower total is recorded"

bin/pi-slop "$d/nope" > "$d/o" 2>&1 && { echo "FAIL: missing dir passed"; exit 1; }
grep -q 'not a directory' "$d/o" || { echo "FAIL: missing dir gave no diagnosis"; cat "$d/o"; exit 1; }
echo "ok   a missing path is exit 2 with a reason"

# --json is the shape the preflight gate reads
bin/pi-slop "$t" --json | grep -q "\"total\": $want" || { echo "FAIL: --json shape"; exit 1; }
echo "ok   --json carries total"
