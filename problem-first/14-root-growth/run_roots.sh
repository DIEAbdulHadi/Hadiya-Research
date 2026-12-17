#!/bin/sh
cd /home/user/work
for s in 0 1 2 3 4 5 6 7 8 9; do for m in roots rigl set static dense; do
  [ -f out/roots/${m}_$s.json ] || THREADS=1 python3 roots.py /home/user/data/fashion $m $s 40 out/roots/${m}_$s.json > out/roots/${m}_$s.log 2>&1
done; done
echo ALLDONE > out/roots/ALLDONE
