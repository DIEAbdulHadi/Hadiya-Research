#!/bin/sh
# Reproduce every tomlc99 conformance finding in one go.
# Usage: tools/check_tomlc99.sh <path to a tomlc99 checkout>
set -e
T=$1; D=$(cd "$(dirname "$0")" && pwd); B=$(mktemp -d)
cc -g -I$T $D/probe.c $T/toml.c -o $B/probe
run() { printf '%-40s -> ' "$1"; $B/probe "$1"; }
echo "Valid TOML that tomlc99 rejects:"
run "a = \"three apostrophes: '''\""
echo "Invalid TOML that tomlc99 accepts (spec says it must be an error):"
run 'a = 0x'
run 'a = 0o'
run 'a = 0b'
run 'a = 0x_1'
run 'a = 9223372036854775808'
run 'a = 1979-13-01'
run 'a = 1979-02-30'
run 'a = 2023-02-29'
run 'a = 1979-05-68T07:32:00'
run 'a = 25:61:61'
run 'a = 19:32:10z'
run 'a = 1979-05-27T07:32:00+25:00'
