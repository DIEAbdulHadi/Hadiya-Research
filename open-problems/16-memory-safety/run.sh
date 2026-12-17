#!/bin/sh
# Open problem 16 runner. Build first (outside a no-exec folder):
#   gcc -O2 -o heap heap.c ; gcc -O1 -g -fsanitize=address -o heap_asan heap.c
H=${H:-./heap}; HA=${HA:-./heap_asan}
export ASAN_OPTIONS=detect_leaks=0   # the 64 buffers still alive at the end are not a bug
echo "With the two hidden bugs, 50 runs each: how each run ended"
for m in "plain 1" "guard 100" "guard 10" "immune 1"; do
  out=$(for s in $(seq 1 50); do r=$($H $m $s); e=$?; echo "$e $r"; done)
  echo "  $m: $(echo "$out" | awk '{if($1==4)g++; else if($1==3)c++; else if($1==134)l++; else if($2==1||$3==1)i++; else q++} END {printf "caught at the bug by a locked page %d, caught by her marks %d, crashed elsewhere %d, library abort %d, silent %d", g, i, c, l, q}')"
done
echo "  asan: $(for s in $(seq 1 50); do $HA plain 1 $s 2>&1 | grep -qE 'AddressSanitizer: heap' && echo 1 || echo 0; done | awk '{c+=$1} END {print c"/50 reported at the bug"}')"
echo "Time for the same 200,000 messages with no bugs (mean of 5 runs, ms)"
for m in "plain 1" "guard 100" "guard 10" "immune 1"; do
  echo "  $m: $(for s in 1 2 3 4 5; do $H $m $s nobug; done | awk '{t+=$3} END {printf "%.1f", t/NR}')"
done
echo "  asan: $( (for s in 1 2 3 4 5; do $HA plain 1 $s nobug; done) | awk '{t+=$3} END {printf "%.1f", t/NR}')"
