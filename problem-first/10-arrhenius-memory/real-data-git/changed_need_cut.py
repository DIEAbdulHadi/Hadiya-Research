"""Exploratory, decided after seeing the main result: split the scored events by
whether the file needed was the folder's most-used file over its whole history
(a stable need) or not (the need had moved). This split looks at the answer, so
it is a description of where each rule does well, not a test.
Usage: python3 changed_need_cut.py results/  > changed_need_cut.txt
"""
import sys
import numpy as np
REPOS = ["django", "flask", "go", "numpy", "rails", "react", "scikit-learn"]
H, folders = [], set()
for r in REPOS:
    z = np.load(f"{sys.argv[1]}/{r}.npz"); names = list(z["names"]); H.append(z["hit1"])
    folders |= {r + ":" + f for f in z["folder"]}
print(f"folders with at least one scored event: {len(folders)}")
H = np.vstack(H); i = names.index
mu = H[:, i("mostused")]
cols = ["arr_c0.582_tau90", "arr_c0.200_tau180", "actr_d0.5", "actr_d0.7", "actr_d0.8", "newest", "decayed_count_tau7"]
for lab, m in [("needed file was the lifetime most-used file (stable need)", mu > 0),
               ("needed file was not the lifetime most-used file (need had moved)", mu == 0)]:
    print(f"{lab}: {int(m.sum())} events")
    for c in cols:
        print(f"  {c:20s} recall@1 {H[m, i(c)].mean():.4f}")
