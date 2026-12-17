"""Open problem 7b: does the defence only hide its gradients?

A defence that only hides gradients falls to an attack that never uses them.
Here a score-based random search in the style of the Square Attack
(Andriushchenko et al. 2020, arXiv:1912.00049) attacks each defence through its
outputs alone: it starts from a random +/-eps pattern, then repeatedly flips a
random square patch to +/-eps and keeps the change if the defence moves closer
to harm. 1,000 queries per digit.

Harm for a single net: a wrong answer. Harm for a refusing family: all members
agree on the same wrong digit (anything else is refused). The search pushes the
weakest member toward the digit the family as a whole most prefers after the
true one. We report harm under PGD alone (as in adversarial.py), under the
search alone, and the worst case per digit (the attacker keeps whichever
worked). Seeds 0-4, eps 0.1.
"""
import numpy as np
import adversarial as A


def margin(members, X, y, family):
    zs = [m.logits(X) for m in members]
    if not family:
        z = zs[0].copy(); zy = z[np.arange(len(y)), y]; z[np.arange(len(y)), y] = -1e9
        return z.max(1) - zy
    s = sum(zs).copy(); s[np.arange(len(y)), y] = -1e9; t = s.argmax(1)
    out = np.full(len(y), np.inf)
    for z in zs:
        zt = z[np.arange(len(y)), t]; zz = z.copy(); zz[np.arange(len(y)), t] = -1e9
        out = np.minimum(out, zt - zz.max(1))
    return out          # > 0 means every member says the same wrong digit


def square(members, X, y, eps, rng, family, queries=1000):
    n = len(y)
    img = X.reshape(n, 8, 8)
    stripes = rng.choice([-eps, eps], (n, 1, 8))
    Xa = np.clip(img + stripes, 0, 1).reshape(n, 64)
    best = margin(members, Xa, y, family)
    for q in range(queries):
        size = max(1, int(round(8 * np.sqrt(0.3 * (1 - q / queries)))))  # shrinking patches
        r = rng.integers(0, 9 - size, n); c = rng.integers(0, 9 - size, n)
        sign = rng.choice([-eps, eps], n)
        cand = Xa.reshape(n, 8, 8).copy()
        todo = best <= 0
        for i in np.where(todo)[0]:
            cand[i, r[i]:r[i] + size, c[i]:c[i] + size] = np.clip(img[i, r[i]:r[i] + size, c[i]:c[i] + size] + sign[i], 0, 1)
        cand = cand.reshape(n, 64)
        m = margin(members, cand, y, family)
        better = todo & (m > best)
        Xa[better] = cand[better]; best[better] = m[better]
    return best > 0


def pgd_harm(members, X, y, eps, rng, family):
    if not family:
        Xa = A.pgd(members, X, y, eps, rng, steps=A.STEPS, restarts=A.RESTARTS)
        return members[0].logits(Xa).argmax(1) != y
    Xa = A.pgd(members, X, y, eps, rng, steps=A.STEPS, restarts=A.RESTARTS)
    z = sum(m.logits(Xa) for m in members); z[np.arange(len(y)), y] = -1e9; tgt = z.argmax(1)
    Xt = A.pgd(members, X, y, eps, rng, steps=A.STEPS, restarts=A.RESTARTS, target=tgt)
    harm = np.zeros(len(y), bool)
    for Z in (Xa, Xt):
        P = [m.logits(Z).argmax(1) for m in members]
        harm |= np.all([p == P[0] for p in P], axis=0) & (P[0] != y)
    return harm


def main():
    eps = 0.1
    print("Open problem 7b: gradient-free check (square-style random search, 1,000 queries; eps 0.1; seeds 0-4)")
    print("harm = wrong answers given (share of test digits)\n")
    rows = [("advtrain", 0.1, False, "adversarial training (Madry et al.)"),
            ("trio", 0.1, True, "3 same-family + rehearsal + refusal"),
            ("family", 0.1, True, "Hadiya: family + rehearsal + refusal")]
    res = {}
    for seed in range(5):
        rng = np.random.default_rng(seed)
        idx = rng.permutation(len(A.X_ALL)); tr, te = idx[:1300], idx[1300:]
        X, y = A.X_ALL[te], A.Y_ALL[te]
        for kind, adv, fam, name in rows:
            mem = A.build(kind, np.random.default_rng(seed + 50))
            A.train(mem, A.X_ALL[tr], A.Y_ALL[tr], np.random.default_rng(seed + 60), adv_eps=adv)
            hp = pgd_harm(mem, X, y, eps, np.random.default_rng(seed + 70), fam)
            hs = square(mem, X, y, eps, np.random.default_rng(seed + 80), fam)
            res.setdefault(name, []).append((hp.mean(), hs.mean(), (hp | hs).mean()))
        print(f"  seed {seed} done", flush=True)
    print(f"\n{'defence':<40}{'PGD':>8}{'search':>9}{'worst of both':>15}")
    for _, _, _, name in rows:
        a = np.array(res[name])
        print(f"{name:<40}{a[:, 0].mean():8.3f}{a[:, 1].mean():9.3f}{a[:, 2].mean():15.3f}")
    base = np.array(res[rows[0][3]])[:, 2]
    for _, _, _, name in rows[1:]:
        d = np.array(res[name])[:, 2] - base
        print(f"worst-case harm, {name} minus adversarial training: {d.mean():+.3f} (se {d.std(ddof=1) / np.sqrt(5):.3f})")


if __name__ == "__main__":
    main()
