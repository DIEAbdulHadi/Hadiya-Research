"""Idea 8, an immune system for security, on NSL-KDD (Tavallaee et al. 2009).

My immune theory for Hadiya (research/009, dieabdulhadi.online q/31) has learned
memory of past attacks plus an innate sense of what is not self. NSL-KDD fits this:
its official test set (KDDTest+) holds 17 attack types never seen in training
(3,750 records), next to known types.

- Innate, trained on normal traffic only ("self"): negative selection (real-valued
  detectors, after Forrest et al. 1994 and Ji and Dasgupta 2004), and the field's
  standard one-class detectors: k nearest neighbours, LOF, Isolation Forest,
  one-class SVM, PCA reconstruction, an autoencoder.
- Memory: a random forest trained on the training attacks (known pathogens).
- Layered (memory + innate): each score turned into "how unusual for self"
  (its rank among held-out normal records), then combined by max or by mean.

Per seed (10 seeds): 20,000 normal records to learn self, 5,000 other normal
records to set thresholds, and, for choosing settings, a validation set in which
30% of the training attack types are held out as stand-ins for new attacks.
Thresholds give 1% false alarms on held-out normal records. Test: KDDTest+.
Usage: python3 immune_nslkdd.py DATADIR OUT.json
"""
import sys, json
import numpy as np
from sklearn.neighbors import NearestNeighbors, LocalOutlierFactor
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.svm import OneClassSVM
from sklearn.decomposition import PCA
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import roc_auc_score

CAT = [1, 2, 3]
FPR = 0.01


def read(p):
    rows = [l.strip().split(",") for l in open(p) if l.strip()]
    return rows


def encode(train_rows, rows_list):
    cats = [sorted({r[c] for r in train_rows}) for c in CAT]
    num_idx = [i for i in range(41) if i not in CAT]
    tr_num = np.log1p(np.array([[float(r[i]) for i in num_idx] for r in train_rows]))
    lo, hi = tr_num.min(0), tr_num.max(0)
    span = np.where(hi > lo, hi - lo, 1.0)
    out = []
    for rows in rows_list:
        num = (np.log1p(np.array([[float(r[i]) for i in num_idx] for r in rows])) - lo) / span
        oh = []
        for j, c in enumerate(CAT):
            m = np.zeros((len(rows), len(cats[j])))
            pos = {v: k for k, v in enumerate(cats[j])}
            for i, r in enumerate(rows):
                if r[c] in pos:
                    m[i, pos[r[c]]] = 1.0
            oh.append(m)
        out.append(np.hstack([num] + oh))
    return out


class NegativeSelection:
    """Real-valued negative selection with variable-size detectors: a detector is a
    point near self, its radius reaches to the nearest self point minus the self
    radius rs. A record is as unusual as it is deep inside some detector."""
    def __init__(self, rs, sigma, n_det=5000, seed=0, groups=None, n_num=None, uniform=True):
        self.rs, self.sigma, self.n_det, self.rng = rs, sigma, n_det, np.random.default_rng(seed)
        self.groups, self.n_num, self.uniform = groups, n_num, uniform

    def _uniform(self, n, d):
        """random points over the whole feature space: numbers uniform in [0, 1],
        one category picked at random in each categorical group"""
        X = np.zeros((n, d))
        X[:, : self.n_num] = self.rng.random((n, self.n_num))
        start = self.n_num
        for g in self.groups:
            X[np.arange(n), start + self.rng.integers(0, g, n)] = 1.0
            start += g
        return X

    def fit(self, S):
        nn = NearestNeighbors(n_neighbors=1).fit(S)
        cents, radii = [], []
        tries = 0
        while len(cents) < self.n_det and tries < 20:
            base = S[self.rng.integers(0, len(S), self.n_det)]
            cand = base + self.rng.normal(0, self.sigma, base.shape)
            if self.uniform:   # half the candidates anywhere in the space, half near self
                cand[: self.n_det // 2] = self._uniform(self.n_det // 2, S.shape[1])
            d = nn.kneighbors(cand)[0][:, 0] - self.rs
            keep = d > 0
            cents.append(cand[keep]); radii.append(d[keep])
            tries += 1
            if sum(len(c) for c in cents) >= self.n_det:
                break
        self.C = np.vstack(cents)[: self.n_det]; self.R = np.concatenate(radii)[: self.n_det]
        self.nn = NearestNeighbors(n_neighbors=min(20, len(self.C))).fit(self.C)
        return self

    def score(self, X):
        d, i = self.nn.kneighbors(X)
        return np.max(self.R[i] - d, axis=1)


GROUPS, NNUM = None, None


def innate_models(S, rng_seed):
    """name -> list of (setting, fit function returning a scorer)"""
    def knn(k):
        def f():
            nn = NearestNeighbors(n_neighbors=k).fit(S)
            return lambda X: nn.kneighbors(X)[0].mean(1)
        return f
    def lof(k):
        def f():
            m = LocalOutlierFactor(n_neighbors=k, novelty=True).fit(S)
            return lambda X: -m.score_samples(X)
        return f
    def iso(n):
        def f():
            m = IsolationForest(n_estimators=n, random_state=rng_seed).fit(S)
            return lambda X: -m.score_samples(X)
        return f
    def ocsvm(nu):
        def f():
            sub = S[np.random.default_rng(rng_seed).permutation(len(S))[:5000]]
            m = OneClassSVM(nu=nu, gamma="scale").fit(sub)
            return lambda X: -m.decision_function(X)
        return f
    def pca(k):
        def f():
            m = PCA(n_components=k, random_state=rng_seed).fit(S)
            return lambda X: ((X - m.inverse_transform(m.transform(X))) ** 2).sum(1)
        return f
    def ae(h):
        def f():
            m = MLPRegressor(hidden_layer_sizes=(h, max(2, h // 4), h), max_iter=60, random_state=rng_seed).fit(S, S)
            return lambda X: ((X - m.predict(X)) ** 2).sum(1)
        return f
    def ns(rs, sig):
        def f():
            m = NegativeSelection(rs, sig, seed=rng_seed, groups=GROUPS, n_num=NNUM).fit(S)
            return m.score
        return f
    return {
        "knn": [({"k": k}, knn(k)) for k in [1, 5, 20]],
        "lof": [({"k": k}, lof(k)) for k in [10, 30]],
        "isolation_forest": [({"trees": n}, iso(n)) for n in [200]],
        "ocsvm": [({"nu": nu}, ocsvm(nu)) for nu in [0.01, 0.05]],
        "pca": [({"k": k}, pca(k)) for k in [5, 15]],
        "autoencoder": [({"h": h}, ae(h)) for h in [32]],
        "negative_selection": [({"rs": rs, "sigma": sg}, ns(rs, sg)) for rs in [0.02, 0.1] for sg in [0.1, 0.3]],
    }


def ecdf_from(ref):
    ref = np.sort(ref)
    return lambda s: np.searchsorted(ref, s, side="right") / len(ref)


def det_at(score_attack, thr):
    return float(np.mean(score_attack > thr))


def evaluate(score_fn, Nthr, Xte, yte, novel_te, cal=None):
    """threshold at 1% false alarms on held-out normal records Nthr"""
    sn = score_fn(Nthr)
    thr = np.quantile(sn, 1 - FPR)
    st = score_fn(Xte)
    a = yte == 1
    return {"detect_all": det_at(st[a], thr), "detect_known_types": det_at(st[a & ~novel_te], thr),
            "detect_new_types": det_at(st[novel_te], thr), "false_alarms_test": float(np.mean(st[~a] > thr)),
            "auroc": float(roc_auc_score(yte, st))}, (st > thr)


def main():
    d = sys.argv[1]
    tr, te = read(f"{d}/KDDTrain+.txt"), read(f"{d}/KDDTest+.txt")
    Xtr, Xte = encode(tr, [tr, te])
    global GROUPS, NNUM
    GROUPS = [len({r[c] for r in tr}) for c in CAT]; NNUM = 41 - len(CAT)
    ytr = np.array([r[41] != "normal" for r in tr], int); yte = np.array([r[41] != "normal" for r in te], int)
    ntr = np.array([r[41] for r in tr]); nte = np.array([r[41] for r in te])
    known = set(ntr)
    novel_te = np.array([n not in known for n in nte]) & (yte == 1)
    attack_types = sorted(set(ntr[ytr == 1]))
    res = {"n_train": len(tr), "n_test": len(te), "test_attacks": int(yte.sum()), "test_new_type_attacks": int(novel_te.sum()),
           "seeds": []}
    hits = {}
    for seed in range(10):
        rng = np.random.default_rng(seed)
        norm = rng.permutation(np.where(ytr == 0)[0])
        S, Nthr, Nval = Xtr[norm[:20000]], Xtr[norm[20000:25000]], Xtr[norm[25000:30000]]
        held = set(rng.choice(attack_types, size=int(0.3 * len(attack_types)), replace=False))
        att = np.where(ytr == 1)[0]
        att_held = np.array([i for i in att if ntr[i] in held]); att_known = np.array([i for i in att if ntr[i] not in held])
        att_known = rng.permutation(att_known)
        val_att_known, mem_att = att_known[:3000], att_known[3000:]
        val_att_new = rng.permutation(att_held)[:3000] if len(att_held) else np.array([], int)
        Xval = np.vstack([Nval, Xtr[val_att_known], Xtr[val_att_new]])
        yval = np.r_[np.zeros(len(Nval)), np.ones(len(val_att_known) + len(val_att_new))].astype(int)
        newval = np.r_[np.zeros(len(Nval) + len(val_att_known), bool), np.ones(len(val_att_new), bool)]
        # memory for validation: trained on the known (not held-out) attack types only
        mem_v = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=seed).fit(
            np.vstack([S, Xtr[mem_att]]), np.r_[np.zeros(len(S)), np.ones(len(mem_att))])
        mv = lambda X: mem_v.predict_proba(X)[:, 1]
        rec = {"held_out_types_for_tuning": sorted(held)}
        chosen, fitted_innate = {}, {}
        for name, opts in innate_models(S, seed).items():
            best = None
            for setting, f in opts:
                sc = f()
                r, _ = evaluate(sc, Nthr, Xval, yval, newval)
                key = (r["detect_all"], r["auroc"])
                if best is None or key > best[0]:
                    best = (key, setting, sc)
            chosen[name] = best[1]; fitted_innate[name] = best[2]
        # layered: memory + one innate, combination chosen on validation
        best_layer = None
        for name, sc in fitted_innate.items():
            ci, cm = ecdf_from(sc(Nthr)), ecdf_from(mv(Nthr))
            for comb in ["max", "mean"]:
                f = (lambda X, sc=sc, ci=ci, cm=cm: np.maximum(ci(sc(X)), cm(mv(X)))) if comb == "max" else \
                    (lambda X, sc=sc, ci=ci, cm=cm: ci(sc(X)) + cm(mv(X)))
                r, _ = evaluate(f, Nthr, Xval, yval, newval)
                key = (r["detect_all"], r["auroc"])
                if best_layer is None or key > best_layer[0]:
                    best_layer = (key, name, comb)
        rec["settings"] = {**chosen, "layered": {"innate": best_layer[1], "combine": best_layer[2]}}
        # final memory: all training attack types
        mem = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=seed).fit(
            np.vstack([S, Xtr[att]]), np.r_[np.zeros(len(S)), np.ones(len(att))])
        mf = lambda X: mem.predict_proba(X)[:, 1]
        out = {}
        for name, sc in fitted_innate.items():
            r, h = evaluate(sc, Nthr, Xte, yte, novel_te); out[name] = r; hits.setdefault(name, []).append(h)
        r, h = evaluate(mf, Nthr, Xte, yte, novel_te); out["memory_only"] = r; hits.setdefault("memory_only", []).append(h)
        sc = fitted_innate[best_layer[1]]
        ci, cm = ecdf_from(sc(Nthr)), ecdf_from(mf(Nthr))
        lf = (lambda X: np.maximum(ci(sc(X)), cm(mf(X)))) if best_layer[2] == "max" else (lambda X: ci(sc(X)) + cm(mf(X)))
        r, h = evaluate(lf, Nthr, Xte, yte, novel_te); out["layered_memory_plus_innate"] = r; hits.setdefault("layered_memory_plus_innate", []).append(h)
        # layered with negative selection specifically (my immune design as stated)
        sc2 = fitted_innate["negative_selection"]; ci2 = ecdf_from(sc2(Nthr))
        lf2 = (lambda X: np.maximum(ci2(sc2(X)), cm(mf(X)))) if best_layer[2] == "max" else (lambda X: ci2(sc2(X)) + cm(mf(X)))
        r, h = evaluate(lf2, Nthr, Xte, yte, novel_te); out["layered_memory_plus_negative_selection"] = r; hits.setdefault("layered_memory_plus_negative_selection", []).append(h)
        rec["test"] = out
        res["seeds"].append(rec)
        print("seed", seed, {k: round(v["detect_all"], 4) for k, v in out.items()}, rec["settings"]["layered"], flush=True)
    # paired comparisons: per-record detection averaged over seeds, bootstrap over test records
    rng = np.random.default_rng(99)
    H = {k: np.mean(v, axis=0) for k, v in hits.items()}
    a = yte == 1
    comps = {}
    for x, y in [("layered_memory_plus_innate", "memory_only"), ("layered_memory_plus_negative_selection", "memory_only"),
                 ("negative_selection", "knn"), ("layered_memory_plus_innate", "knn"), ("memory_only", "knn")]:
        for part, m in [("all_attacks", a), ("new_types", novel_te), ("known_types", a & ~novel_te), ("normal_false_alarms", ~a)]:
            dlt = H[x][m] - H[y][m]
            bs = [dlt[rng.integers(0, len(dlt), len(dlt))].mean() for _ in range(2000)]
            per_seed = [res["seeds"][s]["test"][x]["detect_all"] - res["seeds"][s]["test"][y]["detect_all"] for s in range(10)] if part == "all_attacks" else None
            comps[f"{x}_minus_{y}:{part}"] = {"diff": float(dlt.mean()), "ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                                               "seeds_ahead": None if per_seed is None else int(sum(p > 0 for p in per_seed))}
    res["paired"] = comps
    json.dump(res, open(sys.argv[2], "w"), indent=1)
    names = list(res["seeds"][0]["test"])
    for k in names:
        v = np.array([[s["test"][k][m] for m in ["detect_all", "detect_known_types", "detect_new_types", "false_alarms_test", "auroc"]] for s in res["seeds"]])
        print(f"{k:40s} detect {v[:,0].mean():.4f}±{v[:,0].std():.4f} known {v[:,1].mean():.4f} new {v[:,2].mean():.4f} false-alarm(test) {v[:,3].mean():.4f} AUROC {v[:,4].mean():.4f}")
    for k, v in comps.items():
        print(k, round(v["diff"], 4), [round(x, 4) for x in v["ci95"]], v["seeds_ahead"])


if __name__ == "__main__":
    main()
