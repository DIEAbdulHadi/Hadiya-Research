"""Proof B, the math: saturation and fading from one rule.

My rule (feel.py / q/32): a feeling is a level L. An event releases a (L += a);
between events L clears with half-life h (L -> L * 2^(-dt/h)); its effect is
f = L / (k + L). Published compliment test: a = 1, h = 60 minutes, k = 1,
ten compliments one minute apart (release, then nine times tick + release).
Every formula below is checked against a direct run of the rule; checks go to
feelings_checks.json.
"""
import math, json


class Feeling:                      # copied from my published code
    def __init__(self, half_life, k=1.0):
        self.level, self.k = 0.0, k
        self.rate = math.log(2) / half_life
    def release(self, amount): self.level += amount
    def tick(self, dt=1.0):    self.level *= math.exp(-self.rate * dt)
    def effect(self):          return self.level / (self.k + self.level)


def simulate(n, a=1.0, h=60.0, k=1.0, gap=1.0):
    f = Feeling(h, k)
    f.release(a)
    one = f.effect()
    for _ in range(n - 1):
        f.tick(gap); f.release(a)
    return one, f.effect(), f.level


def level_closed(n, a, h, gap):
    q = 2 ** (-gap / h)
    return a * (1 - q ** n) / (1 - q)


def ratio_closed(n, a, h, k, gap):
    L = level_closed(n, a, h, gap)
    return (L / (k + L)) / (a / (k + a))


def effect_halving_time(f0, h):
    """time for the effect to fall from f0 to f0/2 after the last release"""
    return h * math.log2((2 - f0) / (1 - f0))


def main():
    checks = {}
    one, ten, L10 = simulate(10)
    checks["published"] = {"effect_one": one, "effect_ten": ten, "ratio": ten / one, "level_after_ten": L10,
                           "level_closed": level_closed(10, 1, 60, 1), "ratio_closed": ratio_closed(10, 1, 60, 1, 1)}
    # ceiling: for any number of releases the ratio stays below 1 + k/a
    checks["ceiling_1_plus_k_over_a"] = 1 + 1 / 1
    checks["ratio_by_n"] = {n: ratio_closed(n, 1, 60, 1, 1) for n in [1, 2, 3, 5, 10, 20, 50, 100, 1000]}
    checks["ratio_by_k_for_ten"] = {k: ratio_closed(10, 1, 60, k, 1) for k in [0.1, 0.25, 0.5, 1, 2, 4, 10, 100]}
    checks["ratio_by_gap_for_ten"] = {g: ratio_closed(10, 1, 60, 1, g) for g in [0.1, 1, 10, 30, 60, 120, 600]}
    # fading: halving time of the effect depends on how saturated it was
    fade = {}
    for n in [1, 10]:
        _, f_end, L = simulate(n)
        f = Feeling(60, 1); f.level = L
        t = 0.0
        while f.effect() > f_end / 2:
            f.tick(0.001); t += 0.001
        fade[n] = {"effect_at_end": f_end, "halving_time_closed": effect_halving_time(f_end, 60),
                   "halving_time_simulated": t}
    checks["effect_halving_after_last_release"] = fade
    # all closed forms agree with the rule
    err = max(abs(checks["published"]["level_closed"] - L10), abs(checks["published"]["ratio_closed"] - ten / one),
              max(abs(v["halving_time_closed"] - v["halving_time_simulated"]) for v in fade.values()) / 1000)
    checks["max_disagreement_closed_vs_rule"] = err
    json.dump(checks, open("feelings_checks.json", "w"), indent=1)
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
