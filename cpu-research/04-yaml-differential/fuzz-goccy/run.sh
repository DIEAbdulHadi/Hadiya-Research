#!/bin/sh
# Fuzz goccy/go-yaml main (edee2f9) with Go's built-in fuzzer.
# Usage: ./run.sh [minutes]   (default 10 per target)
set -e
M=${1:-10}
HERE=$(cd "$(dirname "$0")" && pwd)
W=$HERE/work
rm -rf "$W" && mkdir -p "$W"
git clone -q https://github.com/goccy/go-yaml.git "$W/goccy"
cd "$W/goccy" && git checkout -q edee2f91616c6d73112a13e7c0dbde72ce938877
cp "$HERE"/zz_*_test.go .
export GOFLAGS=-mod=mod
# Seeds: the official yaml-test-suite (data branch) and, if present, ../work/gen1 from ../run.sh
git clone -q --depth 1 -b data https://github.com/yaml/yaml-test-suite.git "$W/yts"
mkdir -p "$W/seeds"; n=0
for f in "$W"/yts/*/in.yaml "$W"/yts/*/*/in.yaml; do n=$((n+1)); cp "$f" "$W/seeds/yts_$n.yaml"; done
[ -d "$HERE/../work/gen1" ] && cp "$HERE"/../work/gen1/*0.yaml "$W/seeds/" 2>/dev/null || true
for T in FuzzResearchUnmarshal FuzzResearchParsePrint FuzzResearchRoundTrip FuzzResearchStringRoundTrip; do
  SEED_DIR="$W/seeds" CRASH_DIR="$W/panics" RT_DIR="$W/roundtrip" SRT_DIR="$W/strings" \
    go test -run=XXX -fuzz="^$T\$" -fuzztime="${M}m" . 2>&1 | tail -2
done
echo "panics (one file per distinct stack): $(ls "$W/panics" 2>/dev/null | grep -c txt || true)"
echo "string round-trip failures logged in $W/strings"
