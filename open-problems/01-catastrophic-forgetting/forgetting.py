"""Open problem 1: catastrophic forgetting.

French (1999): "The problem is how to design a system that is simultaneously
sensitive to, but not radically disrupted by, new input." Kirkpatrick et al.
(2017) gave the standard answer, elastic weight consolidation (EWC).

A digital being keeps her own life as episodes and writes it into her slow
knowledge while she sleeps (research 003, 020). Here that is tested against
EWC on the classic benchmark shape: five tasks learned one after another, each
a fixed shuffle of the pixels of real handwritten digits (the 1,797 UCI 8x8
digits that ship with scikit-learn), like the permuted-MNIST test in the EWC
paper.

Learner: a small network, 64 inputs, 100 hidden units, 10 outputs
(7,510 weights). Every worker gets the same number of learning steps (750 per
task) and, where it keeps anything, the same memory: EWC keeps two numbers per
weight (15,020); replay workers keep 234 digits (234 x 64 = 14,976 numbers).

Workers:
  plain          learn each new task, nothing else
  EWC            plain + a pull back toward weights that mattered before
                 (strength tuned on seeds 0-2)
  replay (day)   every learning step mixes new digits with kept old ones
                 (reservoir sampling; the usual "experience replay")
  sleep replay   by day learn only the new task; at night replay the day's
                 episodes interleaved with kept old ones (night share tuned);
                 keep old episodes chosen at random, by surprise (worst
                 guessed when first seen), or as the most typical of each digit
  keep all       replay every past digit (no memory limit): the ceiling
Scored on seeds 3-12: mean accuracy on all five tasks after the last one.
Python 3 with numpy and scikit-learn:  python forgetting.py > results.txt
"""
import numpy as np
from sklearn.datasets import load_digits

TASKS, STEPS, BATCH, LR = 5, 750, 32, 0.05
BUDGET = 234
X_ALL, Y_ALL = load_digits(return_X_y=True)
X_ALL = X_ALL / 16.0


def split(seed):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(X_ALL))
    tr, te = idx[:1200], idx[1200:]
    perms = [np.arange(64)] + [rng.permutation(64) for _ in range(TASKS - 1)]
    return [(X_ALL[tr][:, p], Y_ALL[tr], X_ALL[te][:, p], Y_ALL[te]) for p in perms]


class Net:
    def __init__(self, rng):
        self.W1 = rng.normal(0, np.sqrt(2 / 64), (64, 100))
        self.b1 = np.zeros(100)
        self.W2 = rng.normal(0, np.sqrt(2 / 100), (100, 10))
        self.b2 = np.zeros(10)

    def params(self):
        return [self.W1, self.b1, self.W2, self.b2]

    def forward(self, X):
        h = np.maximum(0, X @ self.W1 + self.b1)
        z = h @ self.W2 + self.b2
        z -= z.max(1, keepdims=True)
        p = np.exp(z)
        p /= p.sum(1, keepdims=True)
        return h, p

    def grads(self, X, y):
        h, p = self.forward(X)
        n = len(y)
        d = p.copy()
        d[np.arange(n), y] -= 1
        d /= n
        gW2 = h.T @ d
        gb2 = d.sum(0)
        dh = (d @ self.W2.T) * (h > 0)
        return [X.T @ dh, dh.sum(0), gW2, gb2]

    def loss_each(self, X, y):
        _, p = self.forward(X)
        return -np.log(p[np.arange(len(y)), y] + 1e-12)

    def acc(self, X, y):
        return float((self.forward(X)[1].argmax(1) == y).mean())


def fisher(net, X, y, rng, n=300):
    F = [np.zeros_like(w) for w in net.params()]
    for i in rng.choice(len(y), min(n, len(y)), replace=False):
        _, p = net.forward(X[i:i + 1])
        lab = rng.choice(10, p=p[0])  # sampled from the model, as in the EWC paper
        g = net.grads(X[i:i + 1], np.array([lab]))
        for f, gi in zip(F, g):
            f += gi ** 2
    return [f / n for f in F]


def keep(kind, net, X, y, k, rng):
    if kind == "random":
        return rng.choice(len(y), k, replace=False)
    if kind == "surprise":
        order = np.argsort(-net.loss_each(X, y))  # worst guessed first, before learning
    else:  # typical: nearest each digit's mean, taken in turn across digits
        order = np.argsort(np.linalg.norm(X - np.array([X[y == c].mean(0) for c in range(10)])[y], axis=1))
    out, per = [], {c: 0 for c in range(10)}
    for i in order:  # balanced across digits
        if per[y[i]] < k // 10 + 1 and len(out) < k:
            out.append(i)
            per[y[i]] += 1
    return np.array(out)


def run(worker, seed, lam=0.0, night=0.5):
    tasks = split(seed)
    rng = np.random.default_rng(seed + 100)
    net = Net(rng)
    anchors, F = None, None
    memX, memY = np.zeros((0, 64)), np.zeros(0, int)
    store = []  # per-task kept (X, y) for sleep workers
    seen = 0
    for t, (X, y, _, _) in enumerate(tasks):
        pre = None
        if worker.startswith("sleep"):
            pre = keep(worker.split("-")[1], net, X, y, BUDGET, rng)  # judged on first sight
        day = STEPS if not worker.startswith("sleep") else int(STEPS * (1 - night))
        for s in range(STEPS):
            b = rng.choice(len(y), BATCH)
            Xb, yb = X[b], y[b]
            sleeping = worker.startswith("sleep") and s >= day
            if worker in ("replay", "keepall") and len(memY):
                m = rng.choice(len(memY), BATCH)
                Xb, yb = np.vstack([Xb, memX[m]]), np.concatenate([yb, memY[m]])
            if sleeping and store:
                oX = np.vstack([a for a, _ in store])
                oY = np.concatenate([c for _, c in store])
                m = rng.choice(len(oY), BATCH)
                Xb, yb = np.vstack([Xb, oX[m]]), np.concatenate([yb, oY[m]])
            g = net.grads(Xb, yb)
            if worker == "ewc" and F is not None:
                # the pull is capped so one step never overshoots the anchor (plain SGD with a
                # strong EWC pull is unstable otherwise)
                g = [gi + np.minimum(lam * f, 0.9 / LR) * (w - a) for gi, f, w, a in zip(g, F, net.params(), anchors)]
            for w, gi in zip(net.params(), g):
                w -= LR * gi
        # after the task
        if worker == "ewc":
            Fn = fisher(net, X, y, rng)
            F = Fn if F is None else [a + b for a, b in zip(F, Fn)]
            anchors = [w.copy() for w in net.params()]
        elif worker == "replay":
            for i in range(len(y)):  # reservoir sampling over everything seen
                seen += 1
                if len(memY) < BUDGET:
                    memX, memY = np.vstack([memX, X[i]]), np.append(memY, y[i])
                else:
                    j = rng.integers(seen)
                    if j < BUDGET:
                        memX[j], memY[j] = X[i], y[i]
        elif worker == "keepall":
            memX, memY = np.vstack([memX, X]), np.concatenate([memY, y])
        elif worker.startswith("sleep"):
            store.append((X[pre], y[pre]))
            q = BUDGET // len(store)
            store = [(a[:q], c[:q]) for a, c in store]  # earlier picks are the most wanted
    accs = [net.acc(Xt, yt) for _, _, Xt, yt in tasks]
    return float(np.mean(accs)), accs[0], accs[-1]


def mean_se(v):
    v = np.array(v)
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def main():
    print("Open problem 1: catastrophic forgetting (5 shuffled-digit tasks, 750 steps each)")
    print("sanity: one task alone, plain learner, seed 3: accuracy", round(Net_one(), 3))
    lams = [0.3, 1, 3, 10, 30, 100, 300, 1000, 10000]
    tr = {l: np.mean([run("ewc", s, lam=l)[0] for s in range(3)]) for l in lams}
    lam = max(tr, key=tr.get)
    print("EWC strength tuning (seeds 0-2):", {l: round(v, 3) for l, v in tr.items()}, "-> best", lam)
    nights = [0.02, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.98]
    best_night = {}
    for kind in ("random", "surprise", "typical"):
        trn = {n: np.mean([run("sleep-" + kind, s, night=n)[0] for s in range(3)]) for n in nights}
        best_night[kind] = max(trn, key=trn.get)
        print(f"sleep-{kind} night share tuning:", {n: round(v, 3) for n, v in trn.items()}, "-> best", best_night[kind])
    rows = [("plain", {}), ("ewc", {"lam": lam}), ("replay", {})]
    rows += [("sleep-" + k, {"night": best_night[k]}) for k in ("random", "surprise", "typical")]
    rows += [("keepall", {})]
    names = {"plain": "plain", "ewc": "EWC", "replay": "replay by day (reservoir)",
             "sleep-random": "sleep replay, random keep", "sleep-surprise": "sleep replay, surprise keep",
             "sleep-typical": "sleep replay, typical keep", "keepall": "keep all (no limit)"}
    mem = {"plain": 0, "ewc": 15020, "replay": BUDGET * 64, "keepall": "all"}
    res = {}
    print("\nScored on seeds 3-12               mean accuracy, 5 tasks   task 1 after all   last task   memory (numbers kept)")
    for w, kw in rows:
        out = [run(w, s, **kw) for s in range(3, 13)]
        res[w] = [o[0] for o in out]
        m, se = mean_se([o[0] for o in out])
        print(f"{names[w]:<32} {m:8.3f} (se {se:.3f})        {np.mean([o[1] for o in out]):.3f}            {np.mean([o[2] for o in out]):.3f}     {mem.get(w, BUDGET * 64)}", flush=True)
    print("\nPaired differences in mean accuracy (seeds 3-12):")
    for a, b in (("sleep-random", "ewc"), ("sleep-surprise", "ewc"), ("sleep-typical", "ewc"), ("replay", "ewc"),
                 ("sleep-random", "replay"), ("sleep-surprise", "sleep-random"), ("sleep-typical", "sleep-random")):
        m, se = mean_se(np.array(res[a]) - np.array(res[b]))
        print(f"  {names[a]} minus {names[b]}: {m:+.3f} (se {se:.3f})")


def Net_one():
    X, y, Xt, yt = split(3)[0]
    rng = np.random.default_rng(1)
    net = Net(rng)
    for _ in range(STEPS):
        b = rng.choice(len(y), BATCH)
        for w, g in zip(net.params(), net.grads(X[b], y[b])):
            w -= LR * g
    return net.acc(Xt, yt)


if __name__ == "__main__":
    main()
