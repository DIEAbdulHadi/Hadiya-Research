#!/bin/sh
# One command: clone the four libraries at the commits I tested, build every
# harness with libFuzzer + ASan + UBSan, and fuzz each one for SECONDS (default 600).
# Needs clang 18 with compiler-rt (Ubuntu: apt install clang libclang-rt-18-dev).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=${WORK:-$HERE/work}; S=${SECONDS_EACH:-600}
mkdir -p $W/src && cd $W/src
get() { [ -d $2 ] || git clone -q https://github.com/$1/$2.git; git -C $2 checkout -q $3; }
get kgabis parson ec53fb6
get cktan tomlc99 62ce93c
get codeplea tinyexpr ba2e32b
get h2o picohttpparser dd573d8
$HERE/build.sh $W/src $W/bin
for t in tomlc99 parson tinyexpr picohttpparser; do
  mkdir -p $W/corpus/$t $W/crashes/$t
  cp -n $HERE/seeds/$t/* $W/corpus/$t/ 2>/dev/null || true
  (cd $W/crashes/$t && $W/bin/fuzz_$t $W/corpus/$t -max_total_time=$S -timeout=10 \
     -rss_limit_mb=2048 -max_len=8192 -print_final_stats=1 > $W/log_$t.txt 2>&1) &
done
wait
for t in tomlc99 parson tinyexpr picohttpparser; do
  echo "$t: $(grep -h stat::number_of_executed_units $W/log_$t.txt) crashes: $(ls $W/crashes/$t | wc -l)"
done
