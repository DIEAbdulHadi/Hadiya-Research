"""Open problem 14: the frame problem, in practice.

McCarthy and Hayes (1969) asked how a reasoner can know what does NOT change
when it acts, without listing every non-effect. The classic answer is inertia:
assume that nothing changes except an act's stated effects. Real acts have
side effects nobody listed, and the world also changes by itself.

World: 500 facts (true or false). 30 kinds of act. Each kind has 2 stated
effects (always change), and 0 to 5 unlisted side effects, each of which
flips with chance 0.3 when the act is done. Apart from her acts, each fact
flips by itself with chance 1 in 2,000 per step (drift). Each step she does
one act, then may check B facts (B = 5, 10 or 20): a check shows the true
value. Score: share of her 500 beliefs that are wrong, averaged over 5,000
steps.

Workers (all apply stated effects; all spend exactly B checks a step)
  inertia+random   checks B random facts
  oldest-first     checks the facts checked longest ago (round robin)
  footprint        Hadiya: she remembers, from her own life, what each kind
                   of act really changed (her checks after acts show it), and
                   checks the facts most likely to be wrong now: the chance
                   that some act done since her last check changed it (from
                   her remembered footprints) or that it drifted
  oracle-chance    the same rule told the true side-effect chances (ceiling)
Tuned (her prior for an untested fact-act pair) on seeds 0-9, scored on 10-39.
Python 3, numpy.
"""
import math
import numpy as np
from multiprocessing import Pool

F, K, STEPS, FLIP, DRIFT = 500, 30, 5000, 0.3, 1 / 2000


def world(seed):
    rng = np.random.default_rng(seed)
    stated = [rng.choice(F, 2, replace=False) for _ in range(K)]
    side = [rng.choice(F, rng.integers(0, 6), replace=False) for _ in range(K)]
    acts = rng.integers(0, K, STEPS)
    return stated, side, acts, rng


def run(worker, p, seed, B):
    if worker == "footprint2":
        worker = "footprint"
    stated, side, acts, rng = world(seed)
    truth = np.zeros(F, bool); belief = truth.copy()
    last = np.zeros(F)                       # step of last check
    N = np.zeros((K, F))                        # times each kind of act was done since a fact was last checked
    seen = np.zeros((K, F)); changed = np.zeros((K, F))    # her remembered footprints
    true_p = np.zeros((K, F))
    for k in range(K):
        true_p[k, side[k]] = FLIP
    a0 = p.get("prior", 0.01)
    wrong = 0.0
    for t in range(STEPS):
        k = acts[t]
        truth[stated[k]] = ~truth[stated[k]]; belief[stated[k]] = ~belief[stated[k]]
        flips = side[k][rng.random(len(side[k])) < FLIP]
        truth[flips] = ~truth[flips]
        drift = rng.random(F) < DRIFT
        truth[drift] = ~truth[drift]
        N[k] += 1
        if worker == "random":
            pick = rng.choice(F, B, replace=False)
        elif worker == "oldest":
            pick = np.argsort(last, kind="stable")[:B]
        else:
            pr = true_p if worker == "oracle" else (changed + a0) / (seen + 1)
            pr = np.clip(pr, 0, 0.49)
            q = np.exp((N * np.log1p(-2 * pr)).sum(0))     # (1 - 2p)^n over every act since the last check
            odd_a = 0.5 * (1 - q)                            # chance acts left it flipped
            odd_d = 0.5 * (1 - np.exp(-DRIFT * 2 * (t - last)))
            pw = odd_a + odd_d - 2 * odd_a * odd_d
            ne = int(round(p.get("explore", 0) * B))
            if ne and t > 0:
                fresh = np.where(last == t - 1)[0]       # checked last step: only this step's act has touched them since
                probe = rng.choice(fresh, min(ne, len(fresh)), replace=False) if len(fresh) else np.array([], int)
                rest = np.argsort(-pw)
                rest = rest[~np.isin(rest, probe)][:B - len(probe)]
                pick = np.concatenate([probe, rest]).astype(int)
            else:
                pick = np.argsort(-pw)[:B]
        was_wrong = belief[pick] != truth[pick]
        if worker == "footprint":
            act = N[:, pick] > 0
            seen[:, pick] += act
            if p.get("credit", "even") == "even":
                nk = np.maximum(act.sum(0), 1)
                changed[:, pick] += act * (was_wrong / nk)
            else:                                      # credit each act by how likely it was to cause the change
                prc = np.clip((changed[:, pick] + a0) / (seen[:, pick] + 1), 1e-4, 0.49)
                w = N[:, pick] * prc
                changed[:, pick] += w / np.maximum(w.sum(0), 1e-12) * was_wrong
        N[:, pick] = 0
        belief[pick] = truth[pick]; last[pick] = t
        wrong += (belief != truth).mean()
    return wrong / STEPS


GRID = {"random": [{}], "oldest": [{}], "footprint": [{"prior": a} for a in (0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3)],
        "footprint2": [{"prior": a, "credit": c, "explore": e} for a in (0.003, 0.01, 0.03, 0.1) for c in ("even", "lik") for e in (0, 0.1, 0.2, 0.4)],
        "oracle": [{}]}
NAMES = {"random": "inertia + random checks", "oldest": "oldest checked first", "footprint": "Hadiya: remembered footprints",
         "footprint2": "Hadiya 14b: + credit by cause, + probes",
         "oracle": "told the true side effects (ceiling)"}


def main():
    print("Open problem 14: the frame problem in practice (500 facts, 30 kinds of act; tuned on seeds 0-9, scored on 10-39)")
    with Pool(4) as pool:
        for B in (5, 10, 20):
            best = {}
            for w, g in GRID.items():
                if len(g) == 1:
                    best[w] = g[0]; continue
                out = pool.starmap(run, [(w, pp, s, B) for pp in g for s in range(10)])
                sc = [np.mean(out[i*10:(i+1)*10]) for i in range(len(g))]
                best[w] = g[int(np.argmin(sc))]
            held = {w: np.array(pool.starmap(run, [(w, best[w], s, B) for s in range(10, 40)])) for w in GRID}
            print(f"\n{B} checks per step: share of beliefs wrong")
            for w in GRID:
                d = held[w] - held["oldest"]
                cmp = "" if w == "oldest" else f"{d.mean():+.4f} (se {d.std(ddof=1)/math.sqrt(30):.4f})"
                print(f"  {NAMES[w]:<40}{held[w].mean():.4f}   {cmp:<22}{best[w]}", flush=True)


if __name__ == "__main__":
    main()
