#!/bin/sh
# Build every harness with libFuzzer + AddressSanitizer + UndefinedBehaviorSanitizer.
# Usage: ./build.sh <dir with the cloned libraries> <output dir>
set -e
SRC=$1; OUT=$2; mkdir -p "$OUT"
H=$(dirname "$0")/harnesses
F="-g -O1 -fno-omit-frame-pointer -fsanitize=fuzzer,address,undefined -fno-sanitize-recover=undefined"
clang $F -I$SRC/tomlc99 $H/fuzz_tomlc99.c $SRC/tomlc99/toml.c -o $OUT/fuzz_tomlc99
clang $F -I$SRC/parson $H/fuzz_parson.c $SRC/parson/parson.c -o $OUT/fuzz_parson
clang $F -I$SRC/tinyexpr $H/fuzz_tinyexpr.c $SRC/tinyexpr/tinyexpr.c -lm -o $OUT/fuzz_tinyexpr
clang $F -I$SRC/picohttpparser $H/fuzz_picohttpparser.c $SRC/picohttpparser/picohttpparser.c -o $OUT/fuzz_picohttpparser
