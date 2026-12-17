#!/bin/sh
# Run each test file in its own Node process with the stand-in, and sum the counts. Usage: runeach.sh FILE...
H=$(cd "$(dirname "$0")" && pwd); P=0; F=0
for f in "$@"; do
  out=$(node --no-warnings --import $H/standins/tsrun/register.mjs $H/standins/tsrun/run-tests.mjs "$f" 2>&1)
  line=$(echo "$out" | grep -E "^[0-9]+ passed" | tail -1)
  if [ -z "$line" ]; then echo "  LOAD ERROR $f: $(echo "$out" | grep -m1 -E 'Error')"; continue; fi
  p=$(echo "$line" | cut -d' ' -f1); fl=$(echo "$line" | cut -d' ' -f3); P=$((P+p)); F=$((F+fl))
  echo "$out" | grep "FAIL" | sed "s|^|  $(basename $f): |"
done
echo "TOTAL $P passed, $F failed"
