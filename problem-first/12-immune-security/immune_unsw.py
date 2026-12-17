"""Idea 8, confirmation on a second data set: UNSW-NB15 (Moustafa and Slay 2015),
the training and testing partitions as re-encoded in github.com/InitRoot/UNSW_NB15
(categorical fields as numbers; the attack-category column is not in this copy,
so only attack / normal labels are used).

Settings are fixed in advance from NSL-KDD, nothing tuned here:
- memory: random forest, 200 trees, trained on normal + attack records
- innate: 1-nearest-neighbour distance to self (k = 1 was chosen on all 10 NSL-KDD seeds)
- negative selection: rs = 0.02, sigma = 0.3 (chosen on all 10 NSL-KDD seeds)
- isolation forest, 200 trees
- layered: max of the two "how unusual for self" ranks (memory, 1-NN)
Self = 20,000 normal training records; thresholds give 1% false alarms on 5,000
other normal training records. 10 seeds. Test: the testing partition.
The hypothesis written before running: layered memory + 1-NN catches more attacks
than memory alone at the same 1% false-alarm budget.
Usage: python3 immune_unsw.py ZIP OUT.json
"""
import sys, json, zipfile, io, csv
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from immune_nslkdd import NegativeSelection, ecdf_from
from sklearn.neighbors import NearestNeighbors
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import roc_auc_score

CATS = ["xProt", "xServ", "xState"]


def load(zp):
    z = zipfile.ZipFile(zp)
    out = {}
    for n in z.namelist():
        rows = list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8")))
        out["train" if "training" in n else "test"] = rows
    return out


def encode(tr, sets):
    num = [c for c in tr[0] if c not in CATS + ["id", "label"]]
    vals = {c: sorted({r[c] for r in tr}) for c in CATS}
    A = np.log1p(np.maximum(np.array([[float(r[c]) for c in num] for r in tr]), 0))
    lo, hi = A.min(0), A.max(0); span = np.where(hi > lo, hi - lo, 1.0)
    res = []
    for rows in sets:
        X = (np.log1p(np.maximum(np.array([[float(r[c]) for c in num] for r in rows]), 0)) - lo) / span
        parts = [X]
        for c in CATS:
            pos = {v: i for i, v in enumerate(vals[c])}
            m = np.zeros((len(rows), len(vals[c])))
            for i, r in enumerate(rows):
                if r[c] in pos: m[i, pos[r[c]]] = 1
            parts.append(m)
        res.append(np.hstack(parts))
    return res, len(num), [len(vals[c]) for c in CATS]


def main():
    D = load(sys.argv[1])
    (Xtr, Xte), nnum, groups = encode(D["train"], [D["train"], D["test"]])
    ytr = np.array([int(r["label"]) for r in D["train"]]); yte = np.array([int(r["label"]) for r in D["test"]])
    res = {"train_records": len(ytr), "train_attacks": int(ytr.sum()), "test_records": len(yte), "test_attacks": int(yte.sum()), "seeds": []}
    hits = {}
    for seed in range(10):
        rng = np.random.default_rng(seed)
        norm = rng.permutation(np.where(ytr == 0)[0]); att = np.where(ytr == 1)[0]
        S, Nthr = Xtr[norm[:20000]], Xtr[norm[20000:25000]]
        mem = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=seed).fit(
            np.vstack([S, Xtr[att]]), np.r_[np.zeros(len(S)), np.ones(len(att))])
        nn = NearestNeighbors(n_neighbors=1).fit(S)
        ns = NegativeSelection(0.02, 0.3, seed=seed, groups=groups, n_num=nnum).fit(S)
        iso = IsolationForest(n_estimators=200, random_state=seed).fit(S)
        f = {"memory_only": lambda X: mem.predict_proba(X)[:, 1], "knn1": lambda X: nn.kneighbors(X)[0][:, 0],
             "negative_selection": ns.score, "isolation_forest": lambda X: -iso.score_samples(X)}
        cm, ck = ecdf_from(f["memory_only"](Nthr)), ecdf_from(f["knn1"](Nthr))
        f["layered_memory_plus_knn1"] = lambda X: np.maximum(cm(f["memory_only"](X)), ck(f["knn1"](X)))
        cn = ecdf_from(f["negative_selection"](Nthr))
        f["layered_memory_plus_negative_selection"] = lambda X: np.maximum(cm(f["memory_only"](X)), cn(f["negative_selection"](X)))
        out = {}
        for k, g in f.items():
            thr = np.quantile(g(Nthr), 0.99); st = g(Xte)
            h = st > thr
            out[k] = {"detect": float(h[yte == 1].mean()), "false_alarms_test": float(h[yte == 0].mean()), "auroc": float(roc_auc_score(yte, st))}
            hits.setdefault(k, []).append(h)
        res["seeds"].append(out)
        print("seed", seed, {k: round(v["detect"], 4) for k, v in out.items()}, flush=True)
    rng = np.random.default_rng(99)
    H = {k: np.mean(v, 0) for k, v in hits.items()}
    res["paired"] = {}
    for x, y in [("layered_memory_plus_knn1", "memory_only"), ("layered_memory_plus_negative_selection", "memory_only"), ("negative_selection", "knn1")]:
        for part, m in [("attacks_caught", yte == 1), ("false_alarms", yte == 0)]:
            d = H[x][m] - H[y][m]
            bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
            res["paired"][f"{x}_minus_{y}:{part}"] = {"diff": float(d.mean()), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                "seeds_ahead": int(sum(s[x]["detect"] > s[y]["detect"] for s in res["seeds"])) if part == "attacks_caught" else None}
    json.dump(res, open(sys.argv[2], "w"), indent=1)
    print({k: v for k, v in res.items() if k not in ("seeds", "paired")})
    for k in res["seeds"][0]:
        v = np.array([[s[k]["detect"], s[k]["false_alarms_test"], s[k]["auroc"]] for s in res["seeds"]])
        print(f"{k:40s} detect {v[:,0].mean():.4f}±{v[:,0].std():.4f} false-alarm(test) {v[:,1].mean():.4f} AUROC {v[:,2].mean():.4f}")
    for k, v in res["paired"].items():
        print(k, round(v["diff"], 4), [round(a, 4) for a in v["ci95"]], v["seeds_ahead"])


if __name__ == "__main__":
    main()
