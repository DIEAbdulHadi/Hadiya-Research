"""008b: Monoculture against diversity.

008's biggest limit: it treated takeovers in different places as independent.
If every copy of her runs the same software, one flaw can take them all at once.
Here each copy runs one of f software "families" (different hardware, operating
system and code, built separately). Each day, each family has a chance e that a
flaw in it is found and used, taking over every copy of that family at once.
Everything else is as in 008 (consensus, agreement every day):
  site taken over 1e-4/day, copy taken over 1e-4/day, family flaw e per day.
Copies are spread over n places and over the f families in turn.
Exact calculation, checked by day-by-day simulation at higher rates.
Python 3, standard library only:  python monoculture.py > results_monoculture.txt
"""
import itertools
import random

DAYS = 365


def hijack_period(n, f, period, a, b, e):
    A, B, E = (1 - (1 - x) ** period for x in (a, b, e))
    fam = [i % f for i in range(n)]            # copy i: place i, family i mod f
    total = 0.0
    for hit in itertools.product((0, 1), repeat=f):
        p_hit = 1.0
        for h in hit:
            p_hit *= E if h else 1 - E
        # given which families are hit, copies are independent (one per place)
        dist = {0: 1.0}
        for i in range(n):
            q = 1.0 if hit[fam[i]] else 1 - (1 - A) * (1 - B)
            new = {}
            for k, pk in dist.items():
                new[k + 1] = new.get(k + 1, 0.0) + pk * q
                new[k] = new.get(k, 0.0) + pk * (1 - q)
            dist = new
        total += p_hit * sum(pk for k, pk in dist.items() if k > n / 2)
    return total


def yearly(n, f, period, a, b, e):
    h = hijack_period(n, f, period, a, b, e)
    return 1 - (1 - h) ** (DAYS // period)


def simulate(n, f, period, a, b, e, years, seed):
    rnd = random.Random(seed)
    fam = [i % f for i in range(n)]
    hits = 0
    for _ in range(years):
        bad, hijacked = [False] * n, False
        for day in range(1, DAYS + 1):
            fh = [rnd.random() < e for _ in range(f)]
            for i in range(n):
                if fh[fam[i]] or rnd.random() < a or rnd.random() < b:
                    bad[i] = True
            if day % period == 0:
                if sum(bad) > n / 2:
                    hijacked = True
                bad = [False] * n
        hits += hijacked
    return hits / years


def fmt(p):
    return f"1 in {1 / p:,.0f}" if 0 < p < 1e-4 else f"{100 * p:.3f}%"


def main():
    a = b = 1e-4
    print("008b: monoculture against diversity (consensus, copies in separate places, agreement every day)")
    print("site takeover 1e-4/day, copy takeover 1e-4/day, family flaw e/day\n")
    print(f"{'copies':>6} {'families':>9} {'e = 1e-3/day':>20} {'e = 1e-2/day':>20}")
    for n, fams in ((3, (1, 3)), (5, (1, 2, 3, 5)), (7, (1, 3, 4, 7))):
        for f in fams:
            print(f"{n:>6} {f:>9} {fmt(yearly(n, f, 1, a, b, 1e-3)):>20} {fmt(yearly(n, f, 1, a, b, 1e-2)):>20}")
    print("\ncheck: exact against simulation, 5 copies, agreement every 7 days, rates x20 (10,000 years each)")
    for f in (1, 3, 5):
        ex = yearly(5, f, 7, 20 * a, 20 * b, 20 * 1e-3)
        sm = simulate(5, f, 7, 20 * a, 20 * b, 20 * 1e-3, 10000, seed=f)
        print(f"  families {f}: exact {100 * ex:6.2f}%   simulated {100 * sm:6.2f}%")


if __name__ == "__main__":
    main()
