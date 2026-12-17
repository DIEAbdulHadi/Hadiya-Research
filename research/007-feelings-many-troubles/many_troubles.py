"""007: Feelings against timers when trouble comes in several kinds.

This is the next test named by the authors of "Feelings as half-lives"
(DIEAbdulHadi and Hadiya, dieabdulhadi.online/research/feelings-half-life):
  "Next test: a world with several kinds of trouble, where one timer per kind
   is needed. If a set of tuned timers still beats a set of feelings there,
   the claim that feelings are the better design is wrong."

World (one task per minute, 20,000 minutes):
  each task is one of 3 kinds, chosen at random.
  each kind has its own hidden bad stretches:
    A  short and sharp : start 0.004/min, end 0.10/min, 40% wrong inside
    B  long and mild   : start 0.001/min, end 0.005/min, 15% wrong inside
    C  rare and severe : start 0.0005/min, end 0.02/min, 60% wrong inside
  outside a stretch, 1% of tasks go wrong. A check costs 1 and catches the
  mistake; a missed mistake costs 20. The worker only learns a task was
  wrong by checking it.

Workers (checks with these rules):
  never / always
  one timer      after a found mistake of any kind, check the next n tasks of any kind
  timers by kind one timer per kind (n_A, n_B, n_C)
  one worry      one feeling (half-life, saturation k); every found mistake releases 1
  worries by kind one feeling per kind, each with its own half-life
All tuned workers also have a base check rate. Every tuned worker is tuned the
same way: coordinate search over the same kind of grid, on training seeds 0-9,
then scored on held-out seeds 10-39.
Python 3, standard library only:  python many_troubles.py > results.txt
"""
import math
import random

KINDS = {"A": (0.004, 0.10, 0.40), "B": (0.001, 0.005, 0.15), "C": (0.0005, 0.02, 0.60)}
NAMES = list(KINDS)
MINUTES, CHECK, MISS, BASE_ERR = 20000, 1, 20, 0.01


def world(seed, stretch=1.0):
    """stretch > 1 makes every bad stretch last longer on average (end rates divided)."""
    rnd = random.Random(seed)
    bad = {k: False for k in NAMES}
    tasks = []
    for _ in range(MINUTES):
        for k, (start, end, _) in KINDS.items():
            if rnd.random() < (end / stretch if bad[k] else start):
                bad[k] = not bad[k]
        kind = rnd.choice(NAMES)
        err = KINDS[kind][2] if bad[kind] else BASE_ERR
        tasks.append((kind, rnd.random() < err))
    return tasks


WORLDS = {s: world(s) for s in range(40)}


def run(policy, prm, seed, tasks=None):
    rnd = random.Random(seed + 777)
    base = prm.get("base", 0.0)
    cost = 0
    left = {k: 0 for k in NAMES}
    left_any = 0
    lvl = {k: 0.0 for k in NAMES}
    lvl_any = 0.0
    decay = {k: math.exp(-math.log(2) / prm.get("hl_" + k, prm.get("hl", 1.0))) for k in NAMES}
    decay_any = math.exp(-math.log(2) / prm.get("hl", 1.0))
    ksat = prm.get("k", 1.0)
    for kind, wrong in (tasks if tasks is not None else WORLDS[seed]):
        if policy == "never":
            check = False
        elif policy == "always":
            check = True
        elif policy == "one timer":
            check = left_any > 0 or rnd.random() < base
        elif policy == "timers by kind":
            check = left[kind] > 0 or rnd.random() < base
        elif policy == "one worry":
            check = rnd.random() < max(base, lvl_any / (ksat + lvl_any))
        else:  # worries by kind
            check = rnd.random() < max(base, lvl[kind] / (ksat + lvl[kind]))
        # time passes
        left_any = max(0, left_any - 1)
        left[kind] = max(0, left[kind] - 1)
        lvl_any *= decay_any
        for k in NAMES:
            lvl[k] *= decay[k]
        if check:
            cost += CHECK
            if wrong:
                left_any = prm.get("n", 0)
                left[kind] = prm.get("n_" + kind, 0)
                lvl_any += 1.0
                lvl[kind] += 1.0
        elif wrong:
            cost += MISS
    return cost


def mean(policy, prm, seeds):
    return sum(run(policy, prm, s) for s in seeds) / len(seeds)


TRAIN, TEST = range(0, 10), range(10, 40)
N_GRID = [2, 5, 10, 20, 40, 80, 160, 320]
HL_GRID = [2, 5, 10, 20, 40, 80, 160, 320]
K_GRID = [0.02, 0.05, 0.1, 0.2, 0.5]
BASE_GRID = [0.0, 0.02, 0.05, 0.1, 0.2]

SPACES = {
    "one timer": {"n": N_GRID, "base": BASE_GRID},
    "timers by kind": {"n_A": N_GRID, "n_B": N_GRID, "n_C": N_GRID, "base": BASE_GRID},
    "one worry": {"hl": HL_GRID, "k": K_GRID, "base": BASE_GRID},
    "worries by kind": {"hl_A": HL_GRID, "hl_B": HL_GRID, "hl_C": HL_GRID, "k": K_GRID, "base": BASE_GRID},
}


def tune(policy):
    """Coordinate search: change one setting at a time, keep the best, three passes."""
    space = SPACES[policy]
    prm = {name: grid[len(grid) // 2] for name, grid in space.items()}
    best = mean(policy, prm, TRAIN)
    for _ in range(3):
        for name, grid in space.items():
            for v in grid:
                trial = dict(prm, **{name: v})
                c = mean(policy, trial, TRAIN)
                if c < best:
                    best, prm = c, trial
    return prm, best


def main():
    print("007: feelings against timers when trouble comes in several kinds")
    print("mean cost per world over held-out seeds 10-39 (lower is better)\n")
    rows = [("never", {}, None), ("always", {}, None)]
    for policy in SPACES:
        prm, train = tune(policy)
        rows.append((policy, prm, train))
    results = {}
    for policy, prm, train in rows:
        per_seed = [run(policy, prm, s) for s in TEST]
        results[policy] = per_seed
        shown = {k: v for k, v in prm.items()}
        print(f"{policy:16s} test {sum(per_seed) / len(per_seed):8.0f}   tuned on train: {shown}")
    a, b = results["worries by kind"], results["timers by kind"]
    wins = sum(1 for x, y in zip(a, b) if x < y)
    diff = [x - y for x, y in zip(a, b)]
    m = sum(diff) / len(diff)
    sd = (sum((d - m) ** 2 for d in diff) / (len(diff) - 1)) ** 0.5
    print(f"\nworries by kind minus timers by kind: mean {m:+.0f} per world "
          f"(sd {sd:.0f}, standard error {sd / len(diff) ** 0.5:.0f}); worries cheaper in {wins} of 30 worlds")
    a, b = results["one worry"], results["one timer"]
    print(f"one worry minus one timer: mean {sum(x - y for x, y in zip(a, b)) / 30:+.0f} per world; "
          f"worry cheaper in {sum(1 for x, y in zip(a, b) if x < y)} of 30 worlds")

    # Part 2: the world changes after tuning. Same tuned settings, held-out seeds,
    # but every bad stretch lasts on average 0.5x, 2x or 4x as long as in training.
    print("\nPart 2: the world changes after tuning (bad stretches 0.5x, 2x, 4x as long)")
    tuned = {policy: prm for policy, prm, _ in rows}
    for stretch in (0.5, 2.0, 4.0):
        shifted = {s: world(s, stretch) for s in TEST}
        line = f"  stretch x{stretch:<4g}"
        costs = {}
        for policy in ("never", "timers by kind", "worries by kind"):
            c = [run(policy, tuned[policy], s, shifted[s]) for s in TEST]
            costs[policy] = c
            line += f"  {policy} {sum(c) / len(c):7.0f}"
        d = [x - y for x, y in zip(costs["worries by kind"], costs["timers by kind"])]
        m = sum(d) / len(d)
        se = (sum((x - m) ** 2 for x in d) / (len(d) - 1)) ** 0.5 / len(d) ** 0.5
        line += f"   worries minus timers {m:+.0f} (se {se:.0f})"
        print(line)


if __name__ == "__main__":
    main()
