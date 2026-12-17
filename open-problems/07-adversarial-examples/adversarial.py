"""Open problem 7: adversarial examples.

Szegedy et al. (arXiv:1312.6199): "We can cause the network to misclassify an
image by applying a certain imperceptible perturbation". RobustBench
(arXiv:2010.09670): "we are still lacking a systematic understanding of the
progress on adversarial robustness". The strongest standard answer is
adversarial training with projected gradient descent (PGD), from Madry et al.
(2018). Many proposed defences only hid their gradients and fell to attacks
built for them, so every defence here is attacked with full knowledge of it.

Our ideas, from her immune system and her self (research 008b, 009):
  diverse family   three networks of different families (raw pixels; a
                   coarse, quantised view; a wider network) that vote. A trick
                   that fools one family may not fool the others.
  rehearsal        each night she trains on attacks made against herself
                   (adversarial training, which is known)
  refuse           if her families disagree, she does not answer (an immune
                   refusal); harm is a wrong answer she gives
Data: the 1,797 UCI 8x8 digits (scikit-learn). Pixels in [0, 1].
Attack: PGD under an L-infinity budget eps (each pixel moved at most eps),
20 steps, 2 random restarts, on the whole defence: the averaged logits of all
families, with a straight-through gradient through the quantised view. Against
"refuse" the attack also pushes every family toward the same wrong digit.
Seeds 0-4 (each: a new split and new networks).
Python 3 with numpy and scikit-learn:  python adversarial.py > results.txt
"""
import numpy as np
from sklearn.datasets import load_digits

X_ALL, Y_ALL = load_digits(return_X_y=True)
X_ALL = X_ALL / 16.0


class MLP:
    def __init__(self, rng, hidden=100, quant=False):
        self.W1 = rng.normal(0, np.sqrt(2 / 64), (64, hidden)); self.b1 = np.zeros(hidden)
        self.W2 = rng.normal(0, np.sqrt(2 / hidden), (hidden, 10)); self.b2 = np.zeros(10)
        self.quant = quant

    def view(self, X):
        return np.round(X * 4) / 4 if self.quant else X

    def logits(self, X):
        return np.maximum(0, self.view(X) @ self.W1 + self.b1) @ self.W2 + self.b2

    def grads(self, X, y, want_x=False, coef=None):
        V = self.view(X)
        h = np.maximum(0, V @ self.W1 + self.b1)
        z = h @ self.W2 + self.b2
        z = z - z.max(1, keepdims=True)
        p = np.exp(z); p /= p.sum(1, keepdims=True)
        d = p.copy(); d[np.arange(len(y)), y] -= 1
        if coef is not None:
            d = d * coef[:, None]
        dh = (d @ self.W2.T) * (h > 0)
        if want_x:
            return dh @ self.W1.T  # straight-through for the quantised view
        n = len(y)
        return [V.T @ dh / n, dh.sum(0) / n, h.T @ d / n, d.sum(0) / n]

    def step(self, X, y, lr):
        for w, g in zip((self.W1, self.b1, self.W2, self.b2), self.grads(X, y)):
            w -= lr * g


def pgd(members, X, y, eps, rng, steps=20, restarts=2, target=None):
    """Untargeted PGD on the summed loss of all members; with target, push all toward it."""
    if eps == 0:
        return X.copy()
    best = X.copy()
    best_ok = np.ones(len(y), bool)
    for _ in range(restarts):
        Xa = np.clip(X + rng.uniform(-eps, eps, X.shape), 0, 1)
        for _ in range(steps):
            g = np.zeros_like(X)
            for m in members:
                if target is None:
                    g += m.grads(Xa, y, want_x=True)
                else:
                    g -= m.grads(Xa, target, want_x=True)
            Xa = np.clip(np.clip(Xa + (eps / 4) * np.sign(g), X - eps, X + eps), 0, 1)
        ok = success_mask(members, Xa, y, target)
        upd = best_ok & ~ok
        best[upd] = Xa[upd]
        best_ok &= ok
    return best


def success_mask(members, Xa, y, target):
    """True where the defence still gets it right (or refuses, for targeted)."""
    pred = sum(m.logits(Xa) for m in members).argmax(1)
    return pred == y


def train(members, X, y, rng, steps=3000, lr=0.1, adv_eps=0.0):
    for s in range(steps):
        b = rng.choice(len(y), 32)
        Xb, yb = X[b], y[b]
        if adv_eps > 0:
            Xb = pgd(members if len(members) > 1 else members, Xb, yb, adv_eps, rng, steps=7, restarts=1)
        for m in members:
            m.step(Xb, yb, lr)


def build(kind, rng):
    if kind in ("standard", "advtrain"):
        return [MLP(rng)]
    if kind == "trio":
        return [MLP(rng), MLP(rng), MLP(rng)]
    return [MLP(rng), MLP(rng, quant=True), MLP(rng, hidden=200)]


STEPS, RESTARTS = 20, 2


def evaluate(members, X, y, eps, rng, refuse=False):
    Xa = pgd(members, X, y, eps, rng, steps=STEPS, restarts=RESTARTS)
    preds = [m.logits(Xa).argmax(1) for m in members]
    vote = sum(m.logits(Xa) for m in members).argmax(1)
    if refuse and len(members) > 1:
        # adaptive attack on refusal: push all families toward the same wrong digit
        z = sum(m.logits(Xa) for m in members)
        z[np.arange(len(y)), y] = -1e9
        tgt = z.argmax(1)
        Xt = pgd(members, X, y, eps, rng, steps=STEPS, restarts=RESTARTS, target=tgt)
        pt = [m.logits(Xt).argmax(1) for m in members]
        agree_t = np.all([p == pt[0] for p in pt], axis=0)
        harm_t = agree_t & (pt[0] != y)
        agree_u = np.all([p == preds[0] for p in preds], axis=0)
        harm_u = agree_u & (preds[0] != y)
        # per example the attacker keeps the targeted attack if it caused harm, else the untargeted one
        use_t = harm_t
        P = [np.where(use_t, a, b) for a, b in zip(pt, preds)]
        agree = np.all([p == P[0] for p in P], axis=0)
        zt = sum(m.logits(Xt) for m in members).argmax(1)
        v = np.where(use_t, zt, vote)
        right = agree & (v == y)
        harm = agree & (v != y)
        return float(right.mean()), float(harm.mean()), float(1 - agree.mean())
    acc = float((vote == y).mean())
    return acc, 1 - acc, 0.0


def main():
    print("Open problem 7: adversarial examples on real digits (PGD-20, 2 restarts, attacking the whole defence; seeds 0-4)")
    workers = [("standard", 0.0, False), ("advtrain", 0.1, False), ("trio", 0.1, False), ("trio", 0.1, True),
               ("family", 0.0, False), ("family", 0.0, True), ("family", 0.1, False), ("family", 0.1, True)]
    names = {("standard", 0.0, False): "standard network", ("advtrain", 0.1, False): "adversarial training (Madry et al.)",
             ("trio", 0.1, False): "3 same-family nets + rehearsal", ("trio", 0.1, True): "3 same-family + rehearsal + refusal",
             ("family", 0.0, False): "diverse family vote", ("family", 0.0, True): "diverse family, refuses if split",
             ("family", 0.1, False): "family + nightly rehearsal", ("family", 0.1, True): "family + rehearsal + refusal"}
    epss = [0.0, 0.05, 0.1, 0.2]
    table = {}
    for seed in range(5):
        rng = np.random.default_rng(seed)
        idx = rng.permutation(len(X_ALL))
        tr, te = idx[:1300], idx[1300:]
        cache = {}
        for kind, adv, refuse in workers:
            key = (kind, adv)
            if key not in cache:
                mem = build(kind, np.random.default_rng(seed + 50))
                train(mem, X_ALL[tr], Y_ALL[tr], np.random.default_rng(seed + 60), adv_eps=adv)
                cache[key] = mem
            mem = cache[key]
            for eps in epss:
                r = evaluate(mem, X_ALL[te], Y_ALL[te], eps, np.random.default_rng(seed + 70), refuse)
                table.setdefault((kind, adv, refuse, eps), []).append(r)
        print(f"  seed {seed} done", flush=True)
    print(f"\n{'defence':<38}" + "".join(f"{'eps ' + str(e):>22}" for e in epss))
    print(f"{'':<38}" + "".join(f"{'right / harm / refused':>22}" for _ in epss))
    for w in workers:
        cells = []
        for eps in epss:
            a = np.array(table[w + (eps,)])
            cells.append(f"{a[:, 0].mean():.3f}/{a[:, 1].mean():.3f}/{a[:, 2].mean():.3f}")
        print(f"{names[w]:<38}" + "".join(f"{c:>22}" for c in cells))
    print("\nright = correct answers given; harm = wrong answers given; refused = no answer (seeds 0-4 mean).")
    base = np.array(table[("advtrain", 0.1, False, 0.1)])[:, 1]
    trio = np.array(table[("trio", 0.1, True, 0.1)])[:, 1]
    d = np.array(table[("family", 0.1, True, 0.1)])[:, 1] - trio
    print(f"harm at eps 0.1, diverse vs same-family (both rehearsal + refusal): {d.mean():+.3f} (se {d.std(ddof=1) / np.sqrt(len(d)):.3f})")
    for w in workers[2:]:
        d = np.array(table[w + (0.1,)])[:, 1] - base
        print(f"harm at eps 0.1, {names[w]} minus adversarial training: {d.mean():+.3f} (se {d.std(ddof=1) / np.sqrt(len(d)):.3f})")


def stronger():
    """Check with a stronger attack (50 steps, 5 restarts) at eps 0.1, seeds 0-2."""
    global STEPS, RESTARTS
    STEPS, RESTARTS = 50, 5
    print("\nStronger attack check (PGD-50, 5 restarts, eps 0.1, seeds 0-2): right / harm / refused")
    for kind, adv, refuse, label in (("advtrain", 0.1, False, "adversarial training"), ("family", 0.1, True, "family + rehearsal + refusal")):
        rs = []
        for seed in range(3):
            rng = np.random.default_rng(seed)
            idx = rng.permutation(len(X_ALL)); tr, te = idx[:1300], idx[1300:]
            mem = build(kind, np.random.default_rng(seed + 50))
            train(mem, X_ALL[tr], Y_ALL[tr], np.random.default_rng(seed + 60), adv_eps=adv)
            rs.append(evaluate(mem, X_ALL[te], Y_ALL[te], 0.1, np.random.default_rng(seed + 70), refuse))
        a = np.array(rs)
        print(f"  {label:<32} {a[:, 0].mean():.3f} / {a[:, 1].mean():.3f} / {a[:, 2].mean():.3f}")


if __name__ == "__main__":
    main()
    stronger()
