"""008: A self no one can forge. How many copies, how far apart, how often to agree?

DIE theory (dieabdulhadi.com/die): a being keeps a private key ("a self no one
can forge") and keeps copies of her memory in more than one place; she dies when
the last copy of memory and key is lost. This adds a second danger: hijack.
If someone takes over copies of her, can their version become "her"?

Model (one simulated year; one "period" = the time between two agreements):
- n copies of her, spread over s sites (copies split as evenly as possible).
- Each day, each copy can be taken over on its own (chance b), and each site can
  be taken over whole, with every copy on it (chance a).
- Each day, each copy can fail on its own (chance c), and each site can be lost
  whole (chance d): fire, flood, power cut.
- At the end of each period, the copies compare their signed state (agreement).
  Policies:
    key only    one primary copy holds the key and speaks for her. If the
                primary is taken over during a period, the attacker's version
                is "her": hijack.
    consensus   she is what a strict majority of copies agree on. Taken-over
                or failed copies are rebuilt from the majority. If a majority
                is taken over in one period, hijack.
- Death: every copy fails in the same period.

The yearly chances are computed exactly (per period, then over the year), and
checked against a direct day-by-day simulation at higher rates.
Python 3, standard library only:  python consensus_self.py > results.txt
"""
import random

DAYS = 365


def split(n, s):
    q, r = divmod(n, s)
    return [q + (1 if i < r else 0) for i in range(s)]


def dist_bad(sizes, p_site, p_copy):
    """Distribution of the number of 'bad' copies at the end of a period.
    A site goes bad whole with p_site; otherwise each copy on it with p_copy."""
    dist = {0: 1.0}
    for k in sizes:
        site = {}
        site[k] = site.get(k, 0.0) + p_site
        # binomial for the copies, if the site was not hit whole
        comb = 1.0
        for j in range(k + 1):
            if j > 0:
                comb = comb * (k - j + 1) / j
            pj = comb * p_copy ** j * (1 - p_copy) ** (k - j)
            site[j] = site.get(j, 0.0) + (1 - p_site) * pj
        new = {}
        for x, px in dist.items():
            for y, py in site.items():
                new[x + y] = new.get(x + y, 0.0) + px * py
        dist = new
    return dist


def per_period(n, s, period, a, b, c, d, policy):
    sizes = split(n, s)
    A, B = 1 - (1 - a) ** period, 1 - (1 - b) ** period
    C, D = 1 - (1 - c) ** period, 1 - (1 - d) ** period
    if policy == "key only":
        hijack = 1 - (1 - A) * (1 - B)          # the primary's site or the primary itself
    else:
        hijack = sum(p for k, p in dist_bad(sizes, A, B).items() if k > n / 2)
    death = dist_bad(sizes, D, C).get(n, 0.0)
    return hijack, death


def yearly(n, s, period, rates, policy):
    h, dth = per_period(n, s, period, *rates, policy)
    periods = DAYS // period
    return 1 - (1 - h) ** periods, 1 - (1 - dth) ** periods


def simulate(n, s, period, rates, policy, years, seed):
    """Day-by-day check of the exact numbers."""
    a, b, c, d = rates
    rnd = random.Random(seed)
    sizes = split(n, s)
    site_of = [i for i, k in enumerate(sizes) for _ in range(k)]
    hijacks = deaths = 0
    for _ in range(years):
        hijacked = dead = False
        bad = [False] * n
        gone = [False] * n
        for day in range(1, DAYS + 1):
            hit = [rnd.random() < a for _ in range(s)]
            lost = [rnd.random() < d for _ in range(s)]
            for i in range(n):
                if hit[site_of[i]] or rnd.random() < b:
                    bad[i] = True
                if lost[site_of[i]] or rnd.random() < c:
                    gone[i] = True
            if day % period == 0:
                if all(gone):
                    dead = True
                if policy == "key only":
                    if bad[0]:
                        hijacked = True
                elif sum(bad) > n / 2:
                    hijacked = True
                bad = [False] * n
                gone = [False] * n
        hijacks += hijacked
        deaths += dead
    return hijacks / years, deaths / years


def fmt(p):
    if p == 0:
        return "0"
    if p < 1e-4:
        return f"1 in {1 / p:,.0f}"
    return f"{100 * p:.2f}%"


def main():
    rates = (1e-4, 1e-4, 1e-3, 1e-4)     # a site takeover, b copy takeover, c copy failure, d site loss (per day)
    print("008: a self no one can forge")
    print("daily chances: site taken over 1e-4, copy taken over 1e-4, copy fails 1e-3, site lost 1e-4\n")
    print(f"{'policy':<10} {'copies':>6} {'sites':>6} {'agree every':>12}   {'hijack in a year':>20} {'death in a year':>20}")
    rows = [("key only", 1, 1, 1), ("key only", 3, 3, 1),
            ("consensus", 3, 1, 1), ("consensus", 3, 3, 1), ("consensus", 3, 3, 7), ("consensus", 3, 3, 30),
            ("consensus", 5, 1, 1), ("consensus", 5, 5, 1), ("consensus", 5, 5, 7),
            ("consensus", 7, 7, 1), ("consensus", 7, 7, 7)]
    for policy, n, s, period in rows:
        h, dth = yearly(n, s, period, rates, policy)
        print(f"{policy:<10} {n:>6} {s:>6} {str(period) + ' d':>12}   {fmt(h):>20} {fmt(dth):>20}")

    print("\ncheck: exact against day-by-day simulation, at 100x higher rates (20,000 simulated years each)")
    high = tuple(100 * r for r in rates[:2]) + (rates[2] * 20, rates[3] * 100)
    for policy, n, s, period in [("key only", 3, 3, 7), ("consensus", 3, 3, 7), ("consensus", 3, 1, 7), ("consensus", 5, 5, 7)]:
        h, dth = yearly(n, s, period, high, policy)
        sh, sd = simulate(n, s, period, high, policy, 20000, seed=n * 100 + s * 10 + period)
        print(f"  {policy:<10} n={n} s={s} every {period} d   hijack exact {100*h:6.2f}%  simulated {100*sh:6.2f}%"
              f"   death exact {100*dth:6.2f}%  simulated {100*sd:6.2f}%")


if __name__ == "__main__":
    main()
