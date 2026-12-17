"""Proof A on LoCoMo (Maharana et al. 2024, snap-research/locomo, data/locomo10.json).

Memories = the dialogue turns of a conversation, each stamped with its session's date.
Uses = while the conversation goes on, every new turn recalls the earlier turn that
matches it best by BM25, if that match scores at least half of the new turn's
match with itself; that recall is a use of the earlier turn at the new turn's date. The turn's own creation is its first use.
At question time (one day after the last session), each turn is scored by
BM25(question, turn) and a memory-rule prior, both standardised within the
conversation: score = z(bm25) + w * z(prior). w = 0 is BM25 alone.
Targets = the question's evidence turns; categories 1-4 (category 5 has no answer).
"""
import json, re, math, sys, datetime
import numpy as np
from rank_bm25 import BM25Okapi
from scipy import stats

RT = 8.314 * 310.0
C_PUB, TAU_PUB = 1500 / RT, 90.0
ARR_C = [0.1, 0.3, C_PUB, 1.0, 2.0]
ARR_TAU = [7.0, 30.0, 90.0, 180.0]
ACTR_D = [0.2, 0.3, 0.5, 0.7, 0.9]
W_GRID = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]
STOP = set("a an the and or but of to in on at for with is are was were be been i you he she it we they my your his her its our their me him us them this that these those do did does have has had not no yes so as by from what when where who how why which".split())


def tok(s):
    return [w for w in re.findall(r"[a-z0-9']+", str(s).lower()) if w not in STOP]


def parse_date(s):
    s = s.split(" on ")[-1].strip()
    return datetime.datetime.strptime(s, "%d %B, %Y").toordinal()


def build(conv):
    c = conv["conversation"]
    turns = []
    k = 1
    while f"session_{k}" in c:
        day = parse_date(c[f"session_{k}_date_time"])
        for j, t in enumerate(c[f"session_{k}"]):
            text = t.get("text", "") + " " + t.get("blip_caption", "")
            turns.append((t["dia_id"], day + j * 1e-4, tok(text)))   # turns in order inside a day
        k += 1
    ids = [t[0] for t in turns]
    times = np.array([t[1] for t in turns])
    docs = [t[2] if t[2] else ["_"] for t in turns]
    # uses: each turn recalls its best earlier match
    uses = [[times[i]] for i in range(len(turns))]
    bm_all = BM25Okapi(docs)
    for i in range(1, len(turns)):
        if not turns[i][2]:
            continue
        sc = bm_all.get_scores(turns[i][2])[:i]
        j = int(np.argmax(sc))
        if sc[j] > 0 and sc[j] >= THRESH * np.max(bm_all.get_scores(turns[i][2])):
            uses[j].append(times[i])
    return ids, times, docs, uses, bm_all


def priors(times, uses, tq):
    last = np.array([u[-1] for u in uses])
    dt = np.maximum(tq - last, 1e-3)
    cnt = np.array([len(u) for u in uses], float)
    out = {"newest": -dt, "mostused": cnt}
    for c in ARR_C:
        for tau in ARR_TAU:
            E = np.array([np.sum(np.exp(-(tq - np.array(u)) / tau)) for u in uses])
            out[f"arr_c{c:.3f}_tau{tau:g}"] = c * E - np.log(dt)
    for d in ACTR_D:
        out[f"actr_d{d:g}"] = np.array([np.log(np.sum(np.maximum(tq - np.array(u), 1e-3) ** -d)) for u in uses])
    return out


def z(x):
    s = x.std()
    return (x - x.mean()) / s if s > 0 else x * 0


def metrics(score, targets):
    order = np.argsort(-score, kind="stable")
    ranks = np.empty(len(score), int); ranks[order] = np.arange(1, len(score) + 1)
    tr = sorted(ranks[t] for t in targets)
    return float(tr[0] == 1), float(tr[0] <= 5), float(tr[0])   # best-ranked evidence turn


THRESH = 0.0


def run(thresh):
    global THRESH
    THRESH = thresh
    data = json.load(open(sys.argv[1]))
    rows = []   # one per question: conv, cat, {setting: (r1, r5, rank)}
    for ci, conv in enumerate(data):
        ids, times, docs, uses, bm = build(conv)
        tq = times.max() + 1.0
        P = {k: z(v) for k, v in priors(times, uses, tq).items()}
        pos = {d: i for i, d in enumerate(ids)}
        for q in conv["qa"]:
            if q["category"] == 5:
                continue
            tg = [pos[e.strip()] for e in q.get("evidence", []) if e.strip() in pos]
            if not tg:
                continue
            b = z(bm.get_scores(tok(q["question"])))
            res = {}
            for name, p in P.items():
                for w in W_GRID:
                    res[(name, w)] = metrics(b + w * p, tg)
            rows.append((ci, q["category"], res))
    return rows


def main():
    out = {}
    for thresh in [0.5]:
        rows = run(thresh)
        names = sorted({k[0] for k in rows[0][2]})
        def fam(n):
            return "arr" if n.startswith("arr") else "actr" if n.startswith("actr") else n
        R1 = {k: np.array([r[2][k][0] for r in rows]) for k in rows[0][2]}
        R5 = {k: np.array([r[2][k][1] for r in rows]) for k in rows[0][2]}
        RK = {k: np.array([r[2][k][2] for r in rows]) for k in rows[0][2]}
        n = len(rows)
        print(f"questions {n}; BM25 alone recall@1 {R1[('newest', 0.0)].mean():.4f} @5 {R5[('newest', 0.0)].mean():.4f}")
        fixed = {"arr_published": (f"arr_c{C_PUB:.3f}_tau90",), "actr_0.5": ("actr_d0.5",),
                 "newest": ("newest",), "mostused": ("mostused",)}
        rng = np.random.default_rng(0)
        splits = []
        for s in range(10):
            perm = rng.permutation(n); tr, te = perm[: n // 2], perm[n // 2:]
            pick = {}
            # BM25 alone
            pick["bm25"] = ("newest", 0.0)
            for fname, allowed in [("arr_tuned", [k for k in names if k.startswith("arr")]),
                                   ("actr_tuned", [k for k in names if k.startswith("actr")]),
                                   ("arr_published", list(fixed["arr_published"])),
                                   ("actr_0.5", ["actr_d0.5"]), ("newest", ["newest"]), ("mostused", ["mostused"])]:
                best = max(((R1[(k, w)][tr].mean(), R5[(k, w)][tr].mean(), k, w) for k in allowed for w in W_GRID))
                pick[fname] = (best[2], best[3])
            rec = {f: {"setting": list(pick[f]), "r1": R1[pick[f]][te].mean(), "r5": R5[pick[f]][te].mean(),
                       "mean_rank": RK[pick[f]][te].mean()} for f in pick}
            d1 = R1[pick["arr_tuned"]][te] - R1[pick["actr_tuned"]][te]
            d5 = R5[pick["arr_tuned"]][te] - R5[pick["actr_tuned"]][te]
            dr = RK[pick["arr_tuned"]][te] - RK[pick["actr_tuned"]][te]
            rec["arr_minus_actr"] = {"r1": d1.mean(), "r5": d5.mean(), "mean_rank": dr.mean(),
                                     "p_r1": float(stats.wilcoxon(d1).pvalue) if np.any(d1) else 1.0,
                                     "p_rank": float(stats.wilcoxon(dr).pvalue) if np.any(dr) else 1.0}
            d1b = R1[pick["arr_tuned"]][te] - R1[pick["bm25"]][te]
            rec["arr_minus_bm25"] = {"r1": d1b.mean(), "p_r1": float(stats.wilcoxon(d1b).pvalue) if np.any(d1b) else 1.0}
            splits.append(rec)
        out[thresh] = splits
        for f in ["bm25", "arr_published", "arr_tuned", "actr_0.5", "actr_tuned", "newest", "mostused"]:
            r1 = [s[f]["r1"] for s in splits]; r5 = [s[f]["r5"] for s in splits]; rk = [s[f]["mean_rank"] for s in splits]
            print(f"{f:14s} r@1 {np.mean(r1):.4f} r@5 {np.mean(r5):.4f} rank {np.mean(rk):6.2f}  settings {[tuple(s[f]['setting']) for s in splits][:3]}")
        d = [s["arr_minus_actr"] for s in splits]
        print("arr-actr r@1", [round(x["r1"], 4) for x in d], "p", [round(x["p_r1"], 3) for x in d])
        print("arr-actr rank", [round(x["mean_rank"], 2) for x in d])
        print("arr-bm25 r@1", [round(s["arr_minus_bm25"]["r1"], 4) for s in splits])
    json.dump({str(k): v for k, v in out.items()}, open(sys.argv[2], "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
