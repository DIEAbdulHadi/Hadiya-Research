"""Proof B on real data: MELD (Poria et al. 2019, declare-lab/MELD), emotion labels
for every utterance of 1,432 dialogues from the series Friends, 7 classes.

Task: predict the emotion of each utterance (from the second one of a dialogue on)
from the emotion labels of the earlier utterances only (no words). This asks
whether felt emotion carries over in time like a level that clears with a
half-life, or like a switch (only the last state counts), or like a moving
average (the last n count equally).

Each memory model turns the history into 14 numbers (7 emotions x {same
speaker, other speakers}); a multinomial logistic regression, fitted on the
tuning half, turns them into probabilities. Same regression for every model.
- prior only: no features
- switch: the emotion of the speaker's own last utterance, and of the utterance just before
- moving average: share of each emotion among the last n utterances (own / others), n tuned
- half-life (my rule): level L_e = sum over earlier utterances with emotion e of 2^(-age/h);
  effect L/(k+L); h and k tuned; age in turns (main) or in seconds (secondary)
- half-life without saturation (k -> infinity): the raw level, as an ablation
Splits: 10 random halves of the dialogues (tune / test), plus MELD's own split
(train+dev tune, test). Paired test on per-utterance log-loss, by dialogue.
"""
import csv, sys, json, math, re
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

EMO = ["neutral", "joy", "surprise", "anger", "sadness", "disgust", "fear"]


def ts(s):
    m = re.match(r"(\d+):(\d+):(\d+),(\d+)", s.strip())
    return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000 if m else None


def load(paths):
    dials = {}
    for tag, p in paths:
        for r in csv.DictReader(open(p, encoding="utf-8", errors="replace")):
            key = (tag, int(r["Dialogue_ID"]))
            dials.setdefault(key, []).append((int(r["Utterance_ID"]), r["Speaker"], EMO.index(r["Emotion"]), ts(r["StartTime"])))
    out = []
    for key, u in dials.items():
        u.sort()
        out.append((key, u))
    return out


def feats(dials, model, **p):
    X, y, g = [], [], []
    for di, (key, u) in enumerate(dials):
        secs = [x[3] for x in u]
        mono = all(s is not None for s in secs) and all(b >= a for a, b in zip(secs, secs[1:]))
        for i in range(1, len(u)):
            spk = u[i][1]
            f = np.zeros(14)
            if model == "switch":
                own = [x for x in u[:i] if x[1] == spk]
                if own: f[own[-1][2]] = 1
                f[7 + u[i - 1][2]] = 1
            elif model == "movavg":
                win = u[max(0, i - p["n"]):i]
                for x in win:
                    f[(0 if x[1] == spk else 7) + x[2]] += 1.0 / len(win)
            elif model in ("halflife", "level"):
                for j in range(i):
                    if p.get("secs"):
                        if not mono:
                            age = i - j
                        else:
                            age = max(secs[i] - secs[j], 0.0)
                    else:
                        age = i - j
                    f[(0 if u[j][1] == spk else 7) + u[j][2]] += 2 ** (-age / p["h"])
                if model == "halflife":
                    f = f / (p["k"] + f)
            X.append(f); y.append(u[i][2]); g.append(di)
    return np.array(X), np.array(y), np.array(g)


def fit_eval(Xtr, ytr, Xte, yte):
    if Xtr.shape[1] == 0 or not np.any(Xtr):
        pri = np.bincount(ytr, minlength=7) / len(ytr)
        P = np.tile(pri, (len(yte), 1))
    else:
        m = LogisticRegression(max_iter=2000, C=1.0)
        m.fit(Xtr, ytr)
        P = np.zeros((len(Xte), 7)); P[:, m.classes_] = m.predict_proba(Xte)
    P = np.clip(P, 1e-12, 1)
    ll = -np.log(P[np.arange(len(yte)), yte])
    pred = P.argmax(1)
    return ll, pred


GRIDS = {
    "prior": [{}],
    "switch": [{}],
    "movavg": [{"n": n} for n in [1, 2, 3, 4, 6, 8, 12]],
    "halflife": [{"h": h, "k": k} for h in [0.5, 1, 2, 3, 5, 8, 15] for k in [0.1, 0.3, 1, 3]],
    "level": [{"h": h} for h in [0.5, 1, 2, 3, 5, 8, 15]],
    "halflife_secs": [{"h": h, "k": k, "secs": True} for h in [2, 5, 10, 20, 40, 80] for k in [0.1, 0.3, 1, 3]],
}


def signflip(diff, groups, rng, nperm=10000):
    s = np.bincount(groups, weights=diff); s = s[np.bincount(groups) > 0]
    obs = s.sum()
    null = (rng.choice([-1.0, 1.0], size=(nperm, len(s))) * s).sum(1)
    return float((np.sum(np.abs(null) >= abs(obs)) + 1) / (nperm + 1))


def run_split(dials, tr_idx, te_idx, rng, cache):
    res = {}
    for name, grid in GRIDS.items():
        model = "halflife" if name == "halflife_secs" else name
        best = None
        for p in grid:
            keyp = (model, tuple(sorted(p.items())))
            if keyp not in cache:
                cache[keyp] = feats(dials, model, **p)
            X, y, g = cache[keyp]
            if model == "prior":
                X = X[:, :0]
            tr, te = np.isin(g, tr_idx), np.isin(g, te_idx)
            # tune on a 2-way split of the tuning half
            ga = np.isin(g, tr_idx[: len(tr_idx) // 2]); gb = tr & ~ga
            ll, _ = fit_eval(X[ga], y[ga], X[gb], y[gb])
            ll2, _ = fit_eval(X[gb], y[gb], X[ga], y[ga])
            score = (ll.sum() + ll2.sum()) / (len(ll) + len(ll2))
            if best is None or score < best[0]:
                best = (score, p)
        X, y, g = cache[(model, tuple(sorted(best[1].items())))]
        if model == "prior":
            X = X[:, :0]
        tr, te = np.isin(g, tr_idx), np.isin(g, te_idx)
        ll, pred = fit_eval(X[tr], y[tr], X[te], y[te])
        res[name] = {"setting": best[1], "logloss": float(ll.mean()), "accuracy": float((pred == y[te]).mean()),
                     "macro_f1": float(f1_score(y[te], pred, average="macro", labels=range(7), zero_division=0)),
                     "_ll": ll, "_g": g[te]}
    for a, b in [("halflife", "switch"), ("halflife", "movavg"), ("halflife", "prior"), ("halflife", "level"), ("halflife_secs", "halflife")]:
        d = res[a]["_ll"] - res[b]["_ll"]
        res[f"{a}_minus_{b}"] = {"logloss_diff": float(d.mean()), "p_dialogue_signflip": signflip(d, res[a]["_g"], rng)}
    for k in list(res):
        if isinstance(res[k], dict):
            res[k].pop("_ll", None); res[k].pop("_g", None)
    return res


def main():
    d = sys.argv[1]
    dials = load([("train", f"{d}/train_sent_emo.csv"), ("dev", f"{d}/dev_sent_emo.csv"), ("test", f"{d}/test_sent_emo.csv")])
    n = len(dials)
    y_all = np.array([x[2] for _, u in dials for x in u[1:]], dtype=int)
    print("dialogues", n, "utterances predicted", len(y_all), "class shares", np.round(np.bincount(y_all) / len(y_all), 3))
    rng = np.random.default_rng(7)
    cache, out = {}, {"dialogues": n, "utterances": int(len(y_all)), "splits": []}
    for s in range(10):
        perm = np.random.default_rng(s).permutation(n)
        out["splits"].append(run_split(dials, np.sort(perm[: n // 2]), np.sort(perm[n // 2:]), rng, cache))
        print("split", s, {k: round(v["logloss"], 4) for k, v in out["splits"][-1].items() if "logloss" in v})
    tr = np.array([i for i, (k, _) in enumerate(dials) if k[0] != "test"]); te = np.array([i for i, (k, _) in enumerate(dials) if k[0] == "test"])
    out["meld_official_split"] = run_split(dials, tr, te, rng, cache)
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=float)
    sp = out["splits"]
    for k in GRIDS:
        print(f"{k:14s} logloss {np.mean([x[k]['logloss'] for x in sp]):.4f} acc {np.mean([x[k]['accuracy'] for x in sp]):.4f} "
              f"F1 {np.mean([x[k]['macro_f1'] for x in sp]):.4f} settings {[x[k]['setting'] for x in sp][:4]}")
    for c in ["halflife_minus_switch", "halflife_minus_movavg", "halflife_minus_prior", "halflife_minus_level", "halflife_secs_minus_halflife"]:
        print(c, np.round([x[c]["logloss_diff"] for x in sp], 4), "p max", max(x[c]["p_dialogue_signflip"] for x in sp))
    o = out["meld_official_split"]
    print("official", {k: (round(o[k]["logloss"], 4), round(o[k]["accuracy"], 4), round(o[k]["macro_f1"], 4)) for k in GRIDS})


if __name__ == "__main__":
    main()
