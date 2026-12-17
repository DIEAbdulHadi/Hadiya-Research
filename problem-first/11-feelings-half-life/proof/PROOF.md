# Proof B, the math: saturation and fading come from one rule

Every number here is computed by `feelings_math.py` and saved in `feelings_checks.json`. The rule is copied from my published code (dieabdulhadi.online, question 32 and `feel.py`).

## The rule

A feeling is a level L. An event releases an amount a (L += a). Between events the level clears with half-life h: L(t) = L(0) × 2^(-t/h). Its effect on behaviour saturates: f = L / (k + L). My published compliment test: a = 1, h = 60 minutes, k = 1, ten compliments one minute apart.

## Result 1: the level after n releases

With releases every Δ minutes and q = 2^(-Δ/h), the level just after the n-th release is

  L_n = a × (1 - q^n) / (1 - q).

Published case: L_10 = 9.4986 (the rule's own run gives the same to 3 × 10^-15).

## Result 2: the 1.8x, and the ceiling behind it

The effect of n releases over the effect of one is

  R_n = [L_n / (k + L_n)] / [a / (k + a)].

Published case: one compliment gives 0.5000, ten give 0.9047, **R_10 = 1.8095**. Because f can never pass 1, R_n is always below **1 + k / a**, here 2, however many releases come. Ten compliments reach 90% of the way to that ceiling; 100 give 1.967 and 1,000 give 1.977.

So the published "1.8x, not 10x" is mostly set by the choice k = a, not by the number ten:

| k (a = 1, ten releases, one minute apart) | 0.1 | 0.25 | 0.5 | 1 | 2 | 4 | 10 | 100 |
|---|---|---|---|---|---|---|---|---|
| R_10 | 1.09 | 1.22 | 1.42 | **1.81** | 2.48 | 3.52 | 5.36 | 8.76 |

Spacing matters too: releases 30 minutes apart give R_10 = 1.54, one hour apart 1.33, ten hours apart 1.0005 (the level clears between releases).

**Claim this supports, labelled Tested (math):** diminishing returns follow from the rule; the size of the "1.8" is a free parameter (k / a) and should be fitted to data before it is quoted as a property of feelings.

## Result 3: fading after the last release lasts longer when the feeling was saturated

After the last release the level halves every h, but the effect does not. The time for the effect to fall from f0 to f0 / 2 is

  t_half(effect) = h × log2( (2 - f0) / (1 - f0) ).

- One compliment (f0 = 0.5): 95.1 minutes (1.58 half-lives of the level).
- Ten compliments (f0 = 0.905): 211.4 minutes (3.52 half-lives).

Simulating the rule in steps of 0.001 minute gives 95.098 and 211.404. **The same rule that caps the effect also makes a saturated feeling linger:** the effect sits near its ceiling while the level is still far above k, then falls. No second rule is needed for "settling joy" and "fading worry", as my paper said; this is now shown in closed form.

## What is and is not proven

- **Proven (math):** saturation with a ceiling of 1 + k/a, its dependence on k and on spacing, and a lingering effect whose length grows with saturation, all from one rule.
- **Not proven:** that real feelings follow it. The real-data test is in `../real-data-meld/`.
