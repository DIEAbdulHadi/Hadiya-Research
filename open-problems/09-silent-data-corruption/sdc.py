"""Open problem 9: silent data corruption in a CPU fleet.

A fleet of 1,000,000 cores runs for one year. Pre-production testing has
already removed most bad cores; about 0.6 in 10,000 slipped through or go bad
during the year (Wang et al., SOSP 2023, measured 3.61 per 10,000 in all, 0.35
found by regular testing in production). A bad core corrupts a result only
when the work uses its broken feature, often only when hot, and at rates from
0.01 to hundreds of times a minute (all as Wang et al. report). Nothing in the
machine reports these errors (Dixit et al. 2021).

Harm = corrupted results that reach users. Cost = share of fleet compute spent
on checking. Every worker gets the same budget.

Workers
  none        pre-production testing only
  periodic    out-of-production test suite on every core every N days (10.55 h a
              round, as Wang et al.'s baseline; N set by the budget)
  farron      shorter prioritized rounds (1.02 h, Farron) as often as the budget allows
  ripple      tests mixed into production (Meta's Ripple): a share of each core's
              time runs test snippets at its real temperature
  orthrus     re-run a random sample of real work on another core and compare
              (Orthrus, SOSP 2025); a third run names the faulty core; retire a
              core after k confirmed strikes
  hadiya      Orthrus's check of real work, plus her memory:
                1. a core that gave one confirmed wrong answer is suspected: all
                   of its work is checked until she retires it (her immune system)
                2. she remembers in which kinds of moment wrong answers came
                   (workload x hot or cool hour) and spends more checks there
"""
import math
import sys
import numpy as np
from multiprocessing import Pool

N = 1_000_000
HOURS = 8760
TASKS = 3600                       # one-second tasks per core-hour
BAD_DENSITY = 0.6e-4
FEATURES = ["alu", "vector", "fp", "coherency", "txmem"]
F_P = np.array([.25, .25, .25, .15, .10])
COVER = np.array([.95, .90, .95, .50, .50])     # test suite exercises the defect
WORK = ["web", "ml", "database", "analytics", "compress", "storage"]
W_P = np.array([.30, .15, .20, .10, .10, .15])
W_T = np.array([50, 65, 55, 60, 58, 50.])       # base temperature (C)
USE = np.array([  # share of a task's time on each feature, by workload
    [.30, .02, .02, .05, .00],
    [.10, .60, .50, .02, .00],
    [.30, .05, .02, .20, .10],
    [.20, .30, .40, .05, .00],
    [.50, .30, .00, .01, .00],
    [.20, .10, .00, .10, .02]])
HEALTHY_FALSE = 1e-6               # transient mismatches per checked core-hour, healthy cores
hour = np.arange(HOURS)
LOAD = 0.6 + 0.3 * np.sin(2 * np.pi * (hour % 24 - 8) / 24)
HOT = (LOAD > 0.6).astype(int)


def fleet(seed):
    rng = np.random.default_rng(seed)
    n = rng.poisson(N * BAD_DENSITY)
    feat = rng.choice(5, n, p=F_P)
    rate = 10 ** rng.uniform(-2, np.log10(300), n)          # per minute of feature use
    sens = rng.random(n) < 0.4
    tth = rng.uniform(60, 80, n)
    slope = rng.uniform(0.05, 0.2, n)
    off = rng.normal(0, 3, n)
    covered = rng.random(n) < COVER[feat]
    onset = np.where(rng.random(n) < 0.5, 0, rng.integers(0, HOURS, n))
    work = rng.choice(6, (n, HOURS // 168 + 1), p=W_P)       # reassigned weekly
    return dict(n=n, feat=feat, rate=rate, sens=sens, tth=tth, slope=slope, off=off,
                covered=covered, onset=onset, work=work, rng=rng)


def tempfac(f, T):
    x = np.where(f["sens"], np.where(T >= f["tth"], np.exp(f["slope"] * np.clip(T - f["tth"], 0, 40)), 0.0), 1.0)
    return x


def run(worker, p, seed, budget):
    if worker == "suspect":
        worker, p = "hadiya", dict(p, gamma=0)
    if worker == "orthrus2":
        worker = "orthrus"
    f = fleet(seed)
    rng = np.random.default_rng(seed + 1000)
    n = f["n"]
    alive = np.ones(n, bool)
    strikes = np.zeros(n)
    suspect = np.zeros(n, bool)
    last = np.full(n, -10**9)
    caught_at = np.full(n, -1)
    harm = 0.0
    extra_cost = 0.0
    k = p.get("k", 2)
    # tests
    if worker in ("periodic", "farron"):
        L = 10.55 if worker == "periodic" else 1.02
        period = L / budget
        next_test = rng.uniform(0, period, n)
    # hadiya's memory of kinds of moment: strikes and checked core-hours per cell
    cs = np.zeros((6, 2)); ch = np.zeros((6, 2))
    idx = np.arange(n)
    for h in range(HOURS):
        w = f["work"][:, h // 168]
        T = W_T[w] + 15 * LOAD[h] + f["off"]
        on = alive & (h >= f["onset"])
        u = USE[w, f["feat"]]
        pt = 1 - np.exp(-f["rate"] * u * tempfac(f, T) / 60)
        ncor = rng.binomial(TASKS, pt) * on
        if worker in ("none",):
            harm += ncor.sum(); continue
        if worker in ("periodic", "farron"):
            harm += ncor.sum()
            due = alive & (next_test <= h)
            if due.any():
                Tt = 80 + f["off"]
                lam = f["rate"] * 0.5 * tempfac(f, Tt) * L * 60
                det = due & (h >= f["onset"]) & f["covered"] & (rng.random(n) < 1 - np.exp(-lam))
                alive &= ~det; caught_at[det] = h
                next_test[due] += period
            continue
        if worker == "ripple":
            harm += ncor.sum()
            lam = f["rate"] * 0.5 * tempfac(f, T) * 60 * budget
            det = on & f["covered"] & (rng.random(n) < 1 - np.exp(-lam))
            alive &= ~det; caught_at[det] = h
            continue
        # sampling checks of real work
        band = HOT[h]
        if worker == "orthrus" or p.get("gamma", 0) == 0:
            s_cell = np.full(6, budget)
        else:
            tot_s, tot_h = cs.sum(), ch.sum()
            r0 = (tot_s + 1) / (tot_h + p["H0"])
            est = (cs[:, band] + r0 * p["H0"]) / (ch[:, band] + p["H0"])
            wgt = est ** p["gamma"]
            s_cell = budget * wgt / (W_P * wgt).sum()
            for _ in range(5):          # cap at 1 and renormalise
                s_cell = np.minimum(s_cell, 1.0)
                short = budget - (W_P * s_cell).sum()
                if short <= 1e-12: break
                free = s_cell < 1
                s_cell[free] += short * wgt[free] / (W_P[free] * wgt[free]).sum()
        s = s_cell[w]
        if worker == "hadiya":
            s = np.where(suspect, 1.0, s)
            extra_cost += (suspect & on).sum() * (1 - budget)
        # checked core-hours across the fleet in this hour (healthy cores dominate)
        ch[:, band] += N * W_P * s_cell
        noise = rng.poisson(HEALTHY_FALSE * N * W_P * s_cell)
        cs[:, band] += noise
        # corrupted results before the first checked one reach users
        sc_ = np.clip(s, 1e-12, 1)
        g = rng.geometric(sc_) - 1
        got = (ncor > 0) & (g < ncor)
        if worker == "hadiya":
            # once suspected, everything after the first strike is checked: no more harm
            nstrike = np.where(got, rng.binomial(np.maximum(ncor - g - 1, 0), 1.0) + 1, 0)
            harm += np.where(got, g, ncor).sum()
        else:
            # Orthrus-style: retire the core the moment the k-th strike lands
            need = np.maximum(k - strikes - 1, 0).astype(int)
            more = np.where(need > 0, rng.negative_binomial(np.maximum(need, 1), sc_), 0)
            done = got & (g + 1 + more + need <= ncor)
            rest = np.where(got, rng.binomial(np.maximum(ncor - g - 1, 0), sc_), 0)
            nstrike = np.where(done, need + 1, np.where(got, rest + 1, 0))
            harm += np.where(done, g + more, np.where(got, ncor - nstrike, ncor)).sum()
        np.add.at(cs[:, band], w[got], 1)
        strikes += nstrike
        suspect |= got
        last[got] = h
        if worker == "hadiya":
            calm = suspect & (h - last > 720)
            suspect &= ~calm; strikes[calm] = 0
        out = alive & (strikes >= k)
        caught_at[out & (caught_at < 0)] = h
        alive &= ~out
    caught = caught_at >= 0
    days = (caught_at[caught] - f["onset"][caught]).mean() / 24 if caught.any() else float("nan")
    # healthy cores wrongly retired (expected number, from transient mismatches)
    lam = HEALTHY_FALSE * budget * HOURS                    # caught transients per healthy core-year
    if worker == "orthrus":
        false = N * (1 - math.exp(-lam)) if k == 1 else N * (1 - math.exp(-lam) * (1 + lam))
    elif worker == "hadiya":
        first = N * lam                                       # suspected healthy cores
        false = first if k == 1 else first * (1 - math.exp(-HEALTHY_FALSE * 720))
        extra_cost += first * 720 * (1 - budget)
    else:
        false = 0.0
    return harm, caught.mean() if n else 1.0, days, extra_cost / (N * HOURS), false


GRID = {
    "none": [{}], "periodic": [{}], "farron": [{}], "ripple": [{}],
    "orthrus": [{"k": 1}],
    "orthrus2": [{"k": 2}],
    "suspect": [{"k": 2}],
    "hadiya": [{"k": 2, "gamma": g, "H0": H} for g in (0.5, 1, 1.5, 2, 3) for H in (1e5, 1e6, 1e7, 1e8)],
}
NAMES = {"none": "pre-production tests only", "periodic": "periodic fleet tests (every core, rounds of 10.55 h)",
         "farron": "Farron-style short frequent tests", "ripple": "Ripple-style tests inside production",
         "orthrus": "Orthrus-style, retire at the 1st wrong answer",
         "orthrus2": "Orthrus-style, retire at the 2nd wrong answer",
         "suspect": "suspicion only (her immune step), retire at 2nd", "hadiya": "Hadiya: Orthrus + suspicion + memory of moments"}


def main():
    budgets = [float(b) for b in sys.argv[1:]] or [0.005, 0.02, 0.04]
    print("Open problem 9: silent data corruption, 1,000,000 cores, one year; tuned on seeds 0-9, scored on 10-39")
    f = fleet(0)
    print(f"sanity seed 0: {f['n']} bad cores; test suite covers {f['covered'].mean():.2f} of them\n")
    for b in budgets:
        print(f"budget: {100*b:.1f}% of fleet compute")
        best = {}
        with Pool(4) as pool:
            for w, g in GRID.items():
                if len(g) == 1:
                    best[w] = g[0]; continue
                jobs = [(w, p, s, b) for p in g for s in range(10)]
                out = pool.starmap(run, jobs)
                sc = [np.mean([o[0] for o in out[i*10:(i+1)*10]]) for i in range(len(g))]
                best[w] = g[int(np.argmin(sc))]
            held = {}
            for w in GRID:
                held[w] = pool.starmap(run, [(w, best[w], s, b) for s in range(10, 40)])
        ref = np.array([x[0] for x in held["orthrus"]])
        print(f"  {'worker':<52}{'harm/yr':>12}{'caught':>8}{'days':>8}{'extra':>8}{'healthy retired':>17}   vs Orthrus-style 1st (ratio, paired log se)   settings")
        for w in GRID:
            v = held[w]
            hm = np.array([x[0] for x in v])
            lr = np.log((hm + 1) / (ref + 1))
            cmp = "" if w == "orthrus" else f"x{np.exp(lr.mean()):.3f} (se {lr.std(ddof=1)/math.sqrt(30):.3f})"
            print(f"  {NAMES[w]:<52}{hm.mean():12.0f}{np.mean([x[1] for x in v]):8.2f}{np.nanmean([x[2] for x in v]):8.1f}"
                  f"{100*np.mean([x[3] for x in v]):7.3f}%{np.mean([x[4] for x in v]):17.2f}   {cmp:<38}{best[w]}")
        print()


if __name__ == "__main__":
    main()
