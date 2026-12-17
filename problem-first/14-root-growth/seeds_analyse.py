"""Summarise per-seed result files of saccade.py (idea 4) or roots.py (idea 9):
mean, sd and range over seeds; paired differences per seed (sign count, paired t
and Wilcoxon over seeds); and a bootstrap over test images of the seed-averaged
per-image correctness difference.
Usage: python3 seeds_analyse.py sacc|roots DIR OUT.json > results.txt
"""
import sys, json, glob, os
import numpy as np
from scipy import stats

kind, d, out = sys.argv[1], sys.argv[2], sys.argv[3]
if kind == "sacc":
    models = ["cnn", "cnn30", "ram"]; pat = lambda m: f"{d}/cluttered_{m}_*.json"; key = "test_error"
    pairs = [("ram", "cnn"), ("ram", "cnn30"), ("cnn30", "cnn")]
else:
    models = ["dense", "static", "set", "rigl", "roots"]; pat = lambda m: f"{d}/{m}_*.json"; key = "test_acc"
    pairs = [("roots", "rigl"), ("roots", "set"), ("roots", "static"), ("rigl", "static"), ("set", "static"), ("roots", "dense")]
R = {}
for m in models:
    for f in sorted(glob.glob(pat(m))):
        r = json.load(open(f)); R.setdefault(m, {})[r["seed"]] = r
res = {"per_model": {}, "paired": {}}
for m in models:
    if m not in R:
        continue
    v = np.array([R[m][s][key] for s in sorted(R[m])])
    extra = {}
    if kind == "sacc":
        extra["values_read_per_image"] = R[m][min(R[m])]["values_read_per_image"]
    else:
        extra["weights"] = int(np.mean([R[m][s]["weights"] for s in R[m]]))
    extra["best_epochs"] = [R[m][s]["best_epoch"] for s in sorted(R[m])]
    extra["mean_training_minutes"] = round(float(np.mean([R[m][s]["log"][-1]["minutes"] for s in R[m]])), 1)
    res["per_model"][m] = {"seeds": sorted(R[m]), key: v.tolist(), "mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
                           "min": float(v.min()), "max": float(v.max()), **extra}
    print(f"{m:7s} {key} mean {v.mean():.4f} sd {res['per_model'][m]['sd']:.4f} [{v.min():.4f}, {v.max():.4f}] over {len(v)} seeds  {extra}")
rng = np.random.default_rng(5)
for a, b in pairs:
    if a not in R or b not in R:
        continue
    ss = sorted(set(R[a]) & set(R[b]))
    if len(ss) < 2:
        continue
    da = np.array([R[a][s][key] - R[b][s][key] for s in ss])
    t = stats.ttest_rel([R[a][s][key] for s in ss], [R[b][s][key] for s in ss])
    w = stats.wilcoxon(da) if np.any(da) else None
    ca = np.mean([R[a][s]["test_correct"] for s in ss], 0); cb = np.mean([R[b][s]["test_correct"] for s in ss], 0)
    dd = ca - cb
    bs = [dd[rng.integers(0, len(dd), len(dd))].mean() for _ in range(2000)]
    res["paired"][f"{a}_minus_{b}"] = {"seeds": ss, "diff_mean": float(da.mean()), "a_higher_in": int((da > 0).sum()), "b_higher_in": int((da < 0).sum()),
        "p_paired_t": float(t.pvalue), "p_wilcoxon": float(w.pvalue) if w else 1.0,
        "accuracy_diff_ci95_bootstrap_over_test_images": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
    x = res["paired"][f"{a}_minus_{b}"]
    print(f"{a} - {b} ({key}): {x['diff_mean']:+.4f} over {len(ss)} seeds, {a} higher in {x['a_higher_in']}, lower in {x['b_higher_in']}, "
          f"paired t p {x['p_paired_t']:.3g}, Wilcoxon p {x['p_wilcoxon']:.3g}; accuracy difference over test images 95% CI {x['accuracy_diff_ci95_bootstrap_over_test_images'][0]:+.4f} to {x['accuracy_diff_ci95_bootstrap_over_test_images'][1]:+.4f}")
json.dump(res, open(out, "w"), indent=1)
