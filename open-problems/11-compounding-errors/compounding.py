"""Open problem 11: errors that compound over many steps.

Dziri et al. (2023, arXiv:2305.18654): "performance can rapidly decay with
increased task complexity". If each step is right with probability p, a chain
of n steps is right with about p**n.

The task here uses real handwriting: add two n-digit numbers whose digits are
handwritten UCI images. Every digit must be read; the sum itself is exact. So a
problem is right only if all 2n readings are right, and errors compound.

A helper (a person, or a slower exact tool) can be asked to read digits. Every
worker gets the same budget: on average B digits read by the helper per
problem. The question is where to spend it.

Workers
  plain         one network reads everything, asks nothing
  vote5         self-consistency: five networks of one kind each read the whole
                problem; the most common final answer wins
  ask-answer    hands whole problems to the helper (2n digits each), the ones
                whose answer it is least sure of (product of its readings'
                confidences)
  ask-step      asks the helper for single digits, those its one network is
                least sure of
  ask-verifier  a separate verifier network, trained to predict when a reading
                is wrong (step-level checking, in the spirit of process
                supervision), picks the digits to ask
  hadiya        her diverse family reads each digit; the digits where the family
                disagrees or votes narrowly go to the helper first
Nothing is tuned on the test seeds: helper digits go to the least sure readings
across all problems until the budget is used. Seeds 0-29, each a new split and
new networks. Python 3, numpy, scikit-learn.
"""
import math
import numpy as np
import sys
sys.path.insert(0, "../07-adversarial-examples")
import adversarial as A

P = 400


def softmax(z):
    z = z - z.max(1, keepdims=True); e = np.exp(z); return e / e.sum(1, keepdims=True)


def setup(seed):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(A.Y_ALL))
    tr, ver, te = idx[:900], idx[900:1300], idx[1300:]
    X, Y = A.X_ALL, A.Y_ALL
    one = A.build("standard", np.random.default_rng(seed + 1)); A.train(one, X[tr], Y[tr], np.random.default_rng(seed + 2), steps=2000)
    five = [A.build("standard", np.random.default_rng(seed + 10 + i))[0] for i in range(5)]
    for i, m in enumerate(five):
        A.train([m], X[tr], Y[tr], np.random.default_rng(seed + 20 + i), steps=2000)
    fam = A.build("family", np.random.default_rng(seed + 3)); A.train(fam, X[tr], Y[tr], np.random.default_rng(seed + 4), steps=2000)
    # verifier: learns, from held-out images, when the one network's reading is wrong
    pv = softmax(one[0].logits(X[ver]))
    feats = lambda pr: np.hstack([np.sort(pr, 1)[:, -3:], -np.sum(pr * np.log(pr + 1e-12), 1, keepdims=True)])
    F = feats(pv); wrong = (pv.argmax(1) != Y[ver]).astype(float)
    w = np.zeros(F.shape[1]); b = 0.0
    for _ in range(3000):        # logistic regression
        q = 1 / (1 + np.exp(-(F @ w + b))); g = q - wrong
        w -= 0.5 * F.T @ g / len(g); b -= 0.5 * g.mean()
    ver_score = lambda pr: 1 / (1 + np.exp(-(feats(pr) @ w + b)))     # chance the reading is wrong
    return dict(rng=rng, te=te, one=one, five=five, fam=fam, ver=ver_score)


def evaluate(s, n, B):
    X, Y = A.X_ALL, A.Y_ALL
    rng = np.random.default_rng(1000 + n)
    imgs = s["rng"].choice(s["te"], (P, 2 * n))
    true = Y[imgs]
    flat = imgs.reshape(-1)
    p1 = softmax(s["one"][0].logits(X[flat])); r1 = p1.argmax(1).reshape(P, 2 * n); c1 = p1.max(1).reshape(P, 2 * n)
    budget = int(B * P)
    out = {}
    # plain
    out["plain"] = np.all(r1 == true, 1).mean()
    # self-consistency over five networks: majority over final answers (readings tuple)
    reads = [softmax(m.logits(X[flat])).argmax(1).reshape(P, 2 * n) for m in s["five"]]
    ok = np.zeros(P, bool)
    for i in range(P):
        answers = [tuple(r[i]) for r in reads]
        best = max(set(answers), key=answers.count)
        ok[i] = best == tuple(true[i])
    out["vote5"] = ok.mean()
    # ask whole answers, least sure first (cost 2n each)
    conf = np.prod(c1, 1)
    order = np.argsort(conf); k = budget // (2 * n)
    fixed = np.zeros(P, bool); fixed[order[:k]] = True
    out["ask-answer"] = (fixed | np.all(r1 == true, 1)).mean()

    def ask_digits(score_wrong, reading):
        o = np.argsort(-score_wrong.reshape(-1))[:budget]
        r = reading.reshape(-1).copy(); r[o] = true.reshape(-1)[o]
        return np.all(r.reshape(P, 2 * n) == true, 1).mean()
    out["ask-step"] = ask_digits(1 - c1, r1)
    out["ask-verifier"] = ask_digits(s["ver"](p1).reshape(P, 2 * n), r1)
    # Hadiya: family vote; doubt = disagreement among members + narrow summed vote
    lp = [softmax(m.logits(X[flat])) for m in s["fam"]]
    tot = sum(lp) / 3
    rh = tot.argmax(1)
    agree = np.all([q.argmax(1) == rh for q in lp], axis=0)
    srt = np.sort(tot, 1); margin = srt[:, -1] - srt[:, -2]
    doubt = (~agree) * 1.0 + (1 - margin)
    out["hadiya"] = ask_digits(doubt.reshape(P, 2 * n), rh.reshape(P, 2 * n))
    out["hadiya-noask"] = np.all(rh.reshape(P, 2 * n) == true, 1).mean()
    return out


def main():
    ns, Bs = (1, 2, 4, 8, 16), (0.5, 1, 2)
    print("Open problem 11: errors compounding over many steps (adding two n-digit numbers written as real handwritten digits)")
    print(f"{P} problems per seed, seeds 0-29; helper budget B = average helper-read digits per problem\n")
    res = {}
    for seed in range(30):
        s = setup(seed)
        for n in ns:
            for B in Bs:
                for k, v in evaluate(s, n, B).items():
                    res.setdefault((n, B, k), []).append(v)
        if seed % 10 == 9:
            print(f"  seed {seed} done", flush=True)
    names = ["plain", "vote5", "hadiya-noask", "ask-answer", "ask-step", "ask-verifier", "hadiya"]
    label = {"plain": "one network, no help", "vote5": "self-consistency, 5 networks", "hadiya-noask": "her family, no help",
             "ask-answer": "ask whole answers", "ask-step": "ask least-sure digits", "ask-verifier": "ask digits a verifier flags",
             "hadiya": "Hadiya: ask where her family doubts"}
    for B in Bs:
        print(f"\nhelper budget {B} digits per problem: share of problems fully right")
        print(f"{'worker':<36}" + "".join(f"{'n=' + str(n):>9}" for n in ns) + "   n=16 vs ask-verifier")
        for w in names:
            row = "".join(f"{np.mean(res[(n, B, w)]):9.3f}" for n in ns)
            d = np.array(res[(16, B, w)]) - np.array(res[(16, B, 'ask-verifier')])
            cmp = "" if w == "ask-verifier" else f"{d.mean():+.3f} (se {d.std(ddof=1)/math.sqrt(len(d)):.3f})"
            print(f"{label[w]:<36}{row}   {cmp}")


if __name__ == "__main__":
    main()
