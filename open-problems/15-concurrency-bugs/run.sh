#!/bin/sh
# Open problem 15 runner: 50 runs of each detector on both kinds of bug.
# Build outside a no-exec folder if needed:  gcc -O2 -pthread -o race race.c ; gcc -O1 -g -fsanitize=thread -pthread -o race_tsan race.c
R=${R:-./race}; RT=${RT:-./race_tsan}
for variant in plain locked; do
  echo "bug: $variant check-then-act (starting balance 60; 4 threads x 20,000 transfers)"
  for m in "end 0 0" "end 0 10" "immune 100 0" "immune 10 0" "immune 1 0"; do
    echo "  $m: $(for s in $(seq 1 50); do $R $m $s 60 $variant; done | awk '{c+=$1; t+=$2} END {printf "%d/50 caught, mean %.1f ms per run", c, t/NR/1000}')"
  done
  echo "  threadsanitizer: $(for s in $(seq 1 10); do $RT end 0 0 $s 60 $variant 2>&1 | grep -q 'ThreadSanitizer: data race' && echo 1 || echo 0; done | awk '{c+=$1} END {print c"/10 flagged a race"}'), mean $( (for s in 1 2 3; do $RT end 0 0 $s 60 $variant 2>/dev/null; done) | awk '{t+=$2} END {printf "%.1f", t/NR/1000}') ms per run"
done
