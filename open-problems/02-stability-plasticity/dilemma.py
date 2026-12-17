"""Open problem 2: the stability-plasticity dilemma.

Mermillod, Bugaiska and Bonin (2013): "The stability-plasticity dilemma is a
well-know constraint for artificial and biological neural systems." A learner
that stays plastic forgets; one that stays stable stops learning. Dohare et
al. (arXiv:2306.13812) add a second danger: over long lives networks "may also
lose their ability to learn on new examples".

Two questions, on the same digits world as open problem 1:
 A. Turn each worker's own knob (plain: learning rate; EWC: pull strength;
    sleep replay: share of steps spent asleep) and record two numbers per
    setting: how well it learns each new task (plasticity) and how much it
    keeps of the old ones (stability). Does sleep replay move the whole
    trade-off outward, or only slide along it?
 B. A long life: 20 tasks. Does the ability to learn the newest task fall as
    the being ages, and does sleep replay protect it?
Python 3 with numpy and scikit-learn:  python dilemma.py > results.txt
"""
import sys
import numpy as np
sys.path.insert(0, "../01-catastrophic-forgetting")
import forgetting as F  # noqa: E402

BUDGET = F.BUDGET


def tasks_for(seed, n):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(F.X_ALL))
    tr, te = idx[:1200], idx[1200:]
    perms = [np.arange(64)] + [rng.permutation(64) for _ in range(n - 1)]
    return [(F.X_ALL[tr][:, p], F.Y_ALL[tr], F.X_ALL[te][:, p], F.Y_ALL[te]) for p in perms]


def life(worker, seed, n=5, lr=0.05, lam=10.0, night=0.9, steps=750):
    tasks = tasks_for(seed, n)
    rng = np.random.default_rng(seed + 100)
    net = F.Net(rng)
    Fi = anchors = None
    store = []
    learned = []
    for t, (X, y, Xt, yt) in enumerate(tasks):
        pick = rng.choice(len(y), BUDGET, replace=False) if worker == "sleep" else None
        day = steps if worker != "sleep" else int(steps * (1 - night))
        for s in range(steps):
            b = rng.choice(len(y), F.BATCH)
            Xb, yb = X[b], y[b]
            if worker == "sleep" and s >= day and store:
                oX = np.vstack([a for a, _ in store])
                oY = np.concatenate([c for _, c in store])
                m = rng.choice(len(oY), F.BATCH)
                Xb, yb = np.vstack([Xb, oX[m]]), np.concatenate([yb, oY[m]])
            g = net.grads(Xb, yb)
            if worker == "ewc" and Fi is not None:
                g = [gi + np.minimum(lam * f, 0.9 / lr) * (w - a) for gi, f, w, a in zip(g, Fi, net.params(), anchors)]
            for w, gi in zip(net.params(), g):
                w -= lr * gi
        learned.append(net.acc(Xt, yt))  # plasticity: the new task, right after its day and night
        if worker == "ewc":
            Fn = F.fisher(net, X, y, rng)
            Fi = Fn if Fi is None else [a + b for a, b in zip(Fi, Fn)]
            anchors = [w.copy() for w in net.params()]
        if worker == "sleep":
            store.append((X[pick], y[pick]))
            q = BUDGET // len(store)
            store = [(a[:q], c[:q]) for a, c in store]
    old = [net.acc(Xt, yt) for _, _, Xt, yt in tasks[:-1]]
    return float(np.mean(learned[1:])), float(np.mean(old)), learned


def main():
    seeds = range(3, 8)
    print("Open problem 2: stability and plasticity (5 shuffled-digit tasks; seeds 3-7)")
    print("A. Each worker's own knob. plasticity = new task right after learning it; stability = old tasks after all five\n")
    print(f"{'worker':<8}{'knob':>12}{'plasticity':>12}{'stability':>11}")
    pts = {}
    sweeps = [("plain", "lr", [0.005, 0.01, 0.02, 0.05, 0.1, 0.2]),
              ("ewc", "lam", [0.3, 1, 3, 10, 30, 100, 1000]),
              ("sleep", "night", [0.1, 0.25, 0.5, 0.75, 0.9, 0.95])]
    for worker, knob, vals in sweeps:
        for v in vals:
            out = [life(worker, s, **{knob: v}) for s in seeds]
            pl, st = np.mean([o[0] for o in out]), np.mean([o[1] for o in out])
            pts.setdefault(worker, []).append((pl, st))
            print(f"{worker:<8}{knob + '=' + str(v):>12}{pl:12.3f}{st:11.3f}", flush=True)
    others = pts["plain"] + pts["ewc"]
    dom = sum(1 for a in pts["sleep"] for b in others if a[0] >= b[0] and a[1] >= b[1])
    beaten = [b for b in others if any(a[0] >= b[0] and a[1] >= b[1] for a in pts["sleep"])]
    print(f"\nPlain and EWC settings matched or beaten on both numbers by some sleep setting: {len(beaten)} of {len(others)}")
    print("\nB. A long life of 20 tasks (seeds 3-7): accuracy on each new task right after learning it")
    for worker in ("plain", "ewc", "sleep"):
        res = [life(worker, s, n=20) for s in seeds]
        out = [r[2] for r in res]
        kept = np.mean([r[1] for r in res])
        curve = np.mean(out, axis=0)
        first5, last5 = curve[1:6].mean(), curve[-5:].mean()
        print(f"{worker:<8} tasks 2-6: {first5:.3f}   tasks 16-20: {last5:.3f}   change {last5 - first5:+.3f}   old tasks kept after 20: {kept:.3f}   curve {' '.join(f'{c:.2f}' for c in curve)}", flush=True)


if __name__ == "__main__":
    main()
