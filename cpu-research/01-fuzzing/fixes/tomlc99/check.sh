#!/bin/sh
# One command: check my tomlc99 fixes before and after.
# Clones tomlc99 at the commit I tested, applies the patch to a second copy,
# runs the official TOML 1.0.0 conformance suite on both, then tomlc99's own
# tests and my extra cases on the fixed copy.
# Needs: git, a C compiler, and toml-test on PATH
#   (go install github.com/toml-lang/toml-test/cmd/toml-test@latest)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
W=${WORK:-$HERE/work}; mkdir -p "$W"; cd "$W"
[ -d before ] || git clone -q https://github.com/cktan/tomlc99.git before
git -C before checkout -q 62ce93c
rm -rf after && cp -r before after && (cd after && git apply "$HERE/tomlc99-toml-1.0-conformance.patch")
for v in before after; do
  cc -O1 -I$v $v/toml_json.c $v/toml.c -o $v/toml_json_bin
  printf '%s: ' $v
  toml-test -color=never -toml=1.0.0 ./$v/toml_json_bin 2>&1 | tail -n 2 | tr '\n' ' '; echo
done
echo "tomlc99's own unit test (after):"
cc -I after after/unittest/t1.c after/toml.c -o after/t1 && ./after/t1 && echo "  passed"
echo "tomlc99's own example files (after), expected outputs updated for the 4 cases the fixes change:"
cc -O1 -I after after/toml_cat.c after/toml.c -o after/toml_cat
(cd after/stdex && bash RUN.sh 2>&1 | grep -c '\[OK\]' | sed 's/^/  OK: /'; bash RUN.sh 2>&1 | grep FAILED | sed 's/^/  /'; rm -f *.out)
echo "Cases the conformance suite does not cover (before -> after):"
cc -I before "$HERE/../../tools/probe.c" before/toml.c -o before/probe
cc -I after "$HERE/../../tools/probe.c" after/toml.c -o after/probe
for x in 'a = """C:\\temp\\"""' 'a = """x\\"""y"""' 'a = "it'"'''"'s"' 'a = 0x-1' 'a = 0x0x1'; do
  printf '  %-30s %s  ->  %s\n' "$x" "$(./before/probe "$x")" "$(./after/probe "$x")"
done
