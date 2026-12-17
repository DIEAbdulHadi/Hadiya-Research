"""Tune on one half of the folders, test on the other half, 10 random splits;
then one split by time (tune on the earlier half of each project's scored
events, test on the later half). Paired statistics by folder (folders are
the independent units: a sign-flip test and a bootstrap over folders).
Usage: python3 git_analyse.py OUTDIR results.json
"""
import sys, json, glob, os
import numpy as np

REPOS = ["django", "flask", "go", "numpy", "rails", "react", "scikit-learn"]
PUB_ARR = "arr_c0.582_tau90"
PUB_ACTR = "actr_d0.5"


def load(d):
    H1, H5, RK, REPO, FOLD, TIME, NC = [], [], [], [], [], [], []
    names = None
    info = {}
    for r in REPOS:
        z = np.load(os.path.join(d, r + ".npz"))
        names = list(z["names"])
        H1.append(z["hit1"]); H5.append(z["hit5"]); RK.append(z["rank"])
        n = len(z["hit1"])
        REPO += [r] * n
        FOLD += [r + ":" + f for f in z["folder"]]
        TIME.append(z["time"]); NC.append(z["ncand"])
        info[r] = {"commits_used": int(z["n_commits"]), "eligible_events": int(z["n_eligible"]),
                   "scored_events": n, "sampling_prob": float(z["prob"])}
    return (names, np.vstack(H1), np.vstack(H5), np.vstack(RK), np.array(REPO), np.array(FOLD),
            np.concatenate(TIME), np.concatenate(NC), info)


def best(names, H1, H5, mask, prefix):
    cols = [i for i, n in enumerate(names) if n.startswith(prefix)]
    sc = [(H1[mask, i].mean(), H5[mask, i].mean(), i) for i in cols]
    return max(sc)[2]


def folder_test(diff, folders, rng, nperm=10000, nboot=2000):
    uf, inv = np.unique(folders, return_inverse=True)
    sums = np.bincount(inv, weights=diff)
    cnt = np.bincount(inv)
    obs = sums.sum() / cnt.sum()
    signs = rng.choice([-1.0, 1.0], size=(nperm, len(sums)))
    null = (signs * sums).sum(1) / cnt.sum()
    p = float((np.sum(np.abs(null) >= abs(obs) - 1e-15) + 1) / (nperm + 1))
    bi = rng.integers(0, len(sums), size=(nboot, len(sums)))
    boot = sums[bi].sum(1) / cnt[bi].sum(1)
    return obs, p, [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))], len(sums)


def evaluate(names, H1, H5, RK, tr, te, FOLD, rng):
    idx = {n: i for i, n in enumerate(names)}
    pick = {"arrhenius_published": idx[PUB_ARR], "actr_published": idx[PUB_ACTR],
            "arrhenius_tuned": best(names, H1, H5, tr, "arr_"), "actr_tuned": best(names, H1, H5, tr, "actr_"),
            "decayed_count_tuned": best(names, H1, H5, tr, "decayed_count"),
            "newest_first": idx["newest"], "most_used": idx["mostused"]}
    rec = {k: {"setting": names[i], "recall@1": float(H1[te, i].mean()), "recall@5": float(H5[te, i].mean()),
               "mean_rank": float(RK[te, i].mean())} for k, i in pick.items()}
    for a, b in [("arrhenius_tuned", "actr_tuned"), ("arrhenius_published", "actr_published"),
                 ("arrhenius_tuned", "newest_first"), ("arrhenius_tuned", "decayed_count_tuned")]:
        out = {}
        for m, M in [("recall@1", H1), ("recall@5", H5), ("mean_rank", RK)]:
            d = M[te, pick[a]] - M[te, pick[b]]
            obs, p, ci, nf = folder_test(d, FOLD[te], rng)
            out[m] = {"diff": float(obs), "p_folder_signflip": p, "ci95_folder_bootstrap": ci}
        out["folders"] = nf
        rec[f"{a}_minus_{b}"] = out
    return rec


def main():
    names, H1, H5, RK, REPO, FOLD, TIME, NC, info = load(sys.argv[1])
    rng = np.random.default_rng(2026)
    res = {"projects": info, "events": int(len(H1)), "chance_recall@1": float((1 / NC).mean()),
           "mean_candidates": float(NC.mean()), "folder_splits": [], "per_project": {}}
    uf = np.unique(FOLD)
    for s in range(10):
        r = np.random.default_rng(s)
        tune_f = set(r.choice(uf, size=len(uf) // 2, replace=False))
        tr = np.array([f in tune_f for f in FOLD]); te = ~tr
        res["folder_splits"].append(evaluate(names, H1, H5, RK, tr, te, FOLD, rng))
    # time split: earlier half of each project's events tunes, later half tests
    tr = np.zeros(len(H1), bool)
    for p in REPOS:
        m = REPO == p
        tr[m] = TIME[m] < np.median(TIME[m])
    res["time_split"] = evaluate(names, H1, H5, RK, tr, ~tr, FOLD, rng)
    # per project, with settings tuned on the other six projects
    for p in REPOS:
        te = REPO == p
        res["per_project"][p] = evaluate(names, H1, H5, RK, ~te, te, FOLD, rng)
    # all scored settings on all events, for the record
    res["all_settings_all_events"] = {n: {"recall@1": float(H1[:, i].mean()), "recall@5": float(H5[:, i].mean()),
                                          "mean_rank": float(RK[:, i].mean())} for i, n in enumerate(names)}
    json.dump(res, open(sys.argv[2], "w"), indent=1)
    # summary
    fs = res["folder_splits"]
    print("events", res["events"], "chance r@1", round(res["chance_recall@1"], 4), "mean candidates", round(res["mean_candidates"], 1))
    for k in ["arrhenius_published", "arrhenius_tuned", "actr_published", "actr_tuned", "decayed_count_tuned", "newest_first", "most_used"]:
        print(f"{k:22s} r@1 {np.mean([s[k]['recall@1'] for s in fs]):.4f} r@5 {np.mean([s[k]['recall@5'] for s in fs]):.4f} "
              f"rank {np.mean([s[k]['mean_rank'] for s in fs]):.3f}  {sorted(set(s[k]['setting'] for s in fs))}")
    for c in ["arrhenius_tuned_minus_actr_tuned", "arrhenius_published_minus_actr_published", "arrhenius_tuned_minus_newest_first", "arrhenius_tuned_minus_decayed_count_tuned"]:
        d = [s[c]["recall@1"]["diff"] for s in fs]; p = [s[c]["recall@1"]["p_folder_signflip"] for s in fs]
        d5 = [s[c]["recall@5"]["diff"] for s in fs]; dr = [s[c]["mean_rank"]["diff"] for s in fs]
        print(c, "r@1 diffs", np.round(d, 4), "max p", max(p), "| r@5 mean", round(np.mean(d5), 4), "| rank mean", round(np.mean(dr), 3))
    t = res["time_split"]
    print("time split", {k: round(t[k]["recall@1"], 4) for k in ["arrhenius_tuned", "actr_tuned", "newest_first", "most_used"]},
          t["arrhenius_tuned_minus_actr_tuned"]["recall@1"])
    for p in REPOS:
        x = res["per_project"][p]
        print(p, round(x["arrhenius_tuned"]["recall@1"], 4), round(x["actr_tuned"]["recall@1"], 4),
              x["arrhenius_tuned_minus_actr_tuned"]["recall@1"]["diff"].__round__(4), x["arrhenius_tuned_minus_actr_tuned"]["recall@1"]["p_folder_signflip"])


if __name__ == "__main__":
    main()
