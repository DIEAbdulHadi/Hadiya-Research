"""025b: a fairness check. In power_law.py the power-law feeling's tuned t0, nu
and k stayed at the middle of their grids, which can mean the one-at-a-time
search got stuck. Here t0, nu and k are searched jointly (every combination,
with base and the link settings from power_law.py's result), on seeds 0-9,
and the best is scored on seeds 10-39 in both worlds. nu and k ended at the
edge of their grids here; widen.py searches beyond them.
Python 3, standard library only:  python joint_check.py > results_joint.txt
"""
import itertools
import power_law as m

SETS = {False: {"base": 0.15, "T": 50, "a": 0.5}, True: {"base": 0.1, "T": 10, "a": 0.25}}


def main():
    print("025b: joint search of t0, nu and k for the power-law feeling (link settings from power_law.py)")
    for many, label in ((False, "one timescale"), (True, "many timescales")):
        best = None
        for t0, nu, k in itertools.product(m.GRIDS["power-law feeling"]["t0"], m.GRIDS["power-law feeling"]["nu"], m.GRIDS["power-law feeling"]["k"]):
            for base in (0.05, 0.1, 0.15, 0.2):
                p = dict(SETS[many], t0=t0, nu=nu, k=k, base=base)
                c = m.score("power-law feeling", p, range(10), many)
                if best is None or c < best[0]:
                    best = (c, p)
        held = m.score("power-law feeling", best[1], range(10, 40), many)
        print(f"{label}: best on training {best[0]:.0f} with {best[1]}; held-out mean cost {held:.0f}", flush=True)


if __name__ == "__main__":
    main()
