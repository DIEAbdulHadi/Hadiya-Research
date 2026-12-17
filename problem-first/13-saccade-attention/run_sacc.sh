#!/bin/sh
# 10 seeds of cluttered 60x60: RAM 120 epochs, CNN 20 epochs, CNN on 30x30 20 epochs; two jobs at a time
cd /home/user/work
jobs=""
for s in 0 1 2 3 4 5 6 7 8 9; do
  jobs="$jobs ram:$s:120 cnn:$s:20 cnn30:$s:20"
done
echo $jobs | tr ' ' '\n' | xargs -P 2 -I{} sh -c 'm=$(echo {} | cut -d: -f1); s=$(echo {} | cut -d: -f2); e=$(echo {} | cut -d: -f3); [ -f out/sacc/cluttered_${m}_$s.json ] || THREADS=2 python3 saccade.py /home/user/data/mnist cluttered $m $s $e out/sacc/cluttered_${m}_$s.json > out/sacc/cluttered_${m}_$s.log 2>&1'
echo ALLDONE > out/sacc/ALLDONE
