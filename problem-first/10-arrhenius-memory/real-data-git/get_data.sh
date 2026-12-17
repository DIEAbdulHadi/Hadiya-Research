#!/bin/sh
# Public histories used (cloned 16 December 2026, default branch at that time).
# Snapshot commits: django 976cd713ff, flask 49943b5a, go 8b823515ad, numpy 94b15b5db,
# rails 6a7aafa7f3, react 65d2a639b, scikit-learn 71b0fffcd. To match exactly, use
# "git log ... <commit>" in place of HEAD.
# Blobless clones: only commits and file lists are needed, not file contents.
set -e
mkdir -p data && cd data
for r in pallets/flask django/django scikit-learn/scikit-learn numpy/numpy facebook/react rails/rails golang/go; do
  n=$(basename $r)
  [ -d $n.git ] || git clone -q --filter=blob:none --no-checkout --bare https://github.com/$r $n.git
  git -C $n.git log --no-merges --name-status --no-renames --format='@%ct' HEAD > $n.log
done
cd ..
# Rerun (exact ACT-R sums; about 10 minutes on 4 cores):
# for n in django flask go numpy rails react scikit-learn; do K_EXACT=100000000 python3 git_events.py data/$n.log results/$n.npz 12000; done
# python3 git_analyse.py results results/git_results.json
# python3 ../summarise.py git results/git_results.json > results.txt
# python3 changed_need_cut.py results > changed_need_cut.txt
