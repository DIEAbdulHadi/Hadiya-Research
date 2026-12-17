"""014c: the tuning check (rule added after research 025). forming.py tuned each
worker one setting at a time. Here the main settings of four workers are
searched jointly in world A (new kinds of trouble appear), keeping each
worker's link settings (T, a) from forming.py's result, and the best is scored
on held-out seeds 10-39. If the ranking changes, 014's conclusions change.
Python 3, standard library only:  python joint_check.py > results_joint.txt  (about 15 minutes)
"""
import itertools
import forming as f

HL = [20, 40, 80, 160, 320, 640, 1280, 2560]
K = [0.03, 0.06, 0.125, 0.25, 0.5, 1, 2, 4]
BASE = [0, 0.05, 0.1, 0.15, 0.2, 0.3]
N = [1, 2, 5, 10, 20, 40, 80, 160, 320]
FIXED = {"forming worries": {"T": 25, "a": 0.06}, "forming timers": {"T": 25, "a": 0.25}}


def joint(policy, grid):
    best = None
    keys = list(grid)
    for vals in itertools.product(*grid.values()):
        p = dict(FIXED.get(policy, {}), **dict(zip(keys, vals)))
        c = f.score(policy, p, range(10), f.BIRTH)
        if best is None or c < best[0]:
            best = (c, p)
    held = f.score(policy, best[1], range(10, 40), f.BIRTH)
    return best[1], held


def main():
    print("014c: joint search of main settings, world A (new kinds appear); held-out seeds 10-39")
    print("one-at-a-time results from forming.py for comparison: designed timers 16,155; designed worries 18,243;")
    print("forming worries 14,542; forming timers 13,623\n")
    jobs = [("designed timers", {"n": N, "base": BASE}),
            ("forming timers", {"n": N, "base": BASE}),
            ("designed worries", {"hl": HL, "k": K, "base": BASE}),
            ("forming worries", {"hl": HL, "k": K, "base": BASE})]
    for policy, grid in jobs:
        p, held = joint(policy, grid)
        print(f"{policy:<18} joint search: held-out {held:,.0f}   settings {p}", flush=True)


def widen():
    """k (and hl for designed worries) ended at the edge of the grid above: search beyond it."""
    print("\nwidened beyond the grid edge (k down to 0.004, hl down to 5):")
    for policy in ("designed worries", "forming worries"):
        p, held = joint(policy, {"hl": [5, 10, 20, 40, 80, 160], "k": [0.004, 0.0075, 0.015, 0.03], "base": [0.1, 0.15, 0.2, 0.3]})
        print(f"{policy:<18} widened: held-out {held:,.0f}   settings {p}", flush=True)


if __name__ == "__main__":
    main()
    widen()
