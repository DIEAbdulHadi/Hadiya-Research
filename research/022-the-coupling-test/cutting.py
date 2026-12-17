"""022d: the cutting test (the seventh test as revised in 022c).

Start from the life with all five links of 022b/022c, in the harsh world.
Cut one link at a time and measure what gets worse: the extra cost after a
30% memory damage, after a burst of 60 attacks (10 days each), and the
yearly cost. A link counts as regulating if cutting it makes her recover
worse (positive difference) by more than twice its standard error.
40 runs, same random numbers with and without the cut.
Python 3, standard library only:  python cutting.py > results_cutting.txt
"""
import adaptive as a

a.WORLD = dict(a.HARSH)
SEEDS = range(40)
FULL = set(a.LINKS)


def measure(links):
    year = [a.life(links, s)[0] for s in SEEDS]
    dmg = [a.recovery(links, s, "damage memory") for s in SEEDS]
    att = [a.recovery(links, s, "attack burst") for s in SEEDS]
    return year, dmg, att


def main():
    print("022d: the cutting test, harsh world (40 runs; difference = cut minus all five links; positive = worse without the link)\n")
    full = measure(FULL)
    print(f"all five links: yearly cost {sum(full[0]) / 40:,.0f}; recovery cost after damage {sum(full[1]) / 40:,.0f}, after attack burst {sum(full[2]) / 40:,.0f}\n")
    print(f"{'cut':<26}{'yearly cost':>20}{'recovery after damage':>26}{'after attack burst':>22}   verdict")
    for link in a.LINKS:
        cut = measure(FULL - {link})
        cells, worse = [], 0
        for i in range(3):
            mu, se = a.diff(cut[i], full[i])
            cells.append(f"{mu:+,.0f} (se {se:,.0f})")
            if i > 0 and mu > 2 * se:
                worse += 1
        verdict = "regulating" if worse else "not shown to regulate"
        print(f"{link:<26}{cells[0]:>20}{cells[1]:>26}{cells[2]:>22}   {verdict}")


if __name__ == "__main__":
    main()
