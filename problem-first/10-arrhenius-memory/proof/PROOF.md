# Proof A, the math: why my Arrhenius memory lets an overused memory step aside, and when

Every claim here is checked against exact computation by `arrhenius_math.py`, with my published settings: EA_NEW = 36,000 J/mol, EA_FELT = 6,000, EA_USE = 1,500, TAU = 90 days, A = 10^6 per day, T = 310 K, so RT = 2,577 J/mol. The checks are saved in `checks.json`.

## The rule

A memory's barrier starts at s = EA_NEW (+ EA_FELT if felt). Each use adds EA_USE to the barrier as it stands at that moment; between uses the extra height relaxes back towards s with time constant TAU. The rate is k = A e^(-barrier/RT), and a memory's reach at time t is -k (t - t_last), the log of its strength. Retrieval returns the matching memory with the highest reach.

## Result 1: the rule is a score of recent use and recency, and most constants drop out

Because relaxation is linear and each use adds a fixed EA_USE to the current height, the extra barrier at time t is exactly

  extra(t) = EA_USE × Σ_j e^(-(t - t_j)/TAU)

summed over the memory's past uses t_j. Taking logs of -reach,

  ln(-reach) = ln A - s/RT - extra(t)/RT + ln(t - t_last).

The first two terms are the same for every memory that starts the same way, so ranking by reach is exactly ranking by

  **S_Arrhenius = c × E(t) - ln(t - t_last) + (EA_FELT/RT if felt)**, with c = EA_USE/RT = 0.582 and E(t) = Σ_j e^(-(t - t_j)/90).

E(t) is a count of uses in which each use loses weight over about 90 days. So the rule ranks by how much a memory was used in roughly the last three months, minus the logarithm of how long ago it was last used. A, EA_NEW and T change how strong every memory is, but not which one wins; only c, TAU and the felt bonus (EA_FELT/RT = 2.33) decide the order. Checked: the closed form matches the rule to within 1.8 × 10^-14 and gives the same winner in all 2,000 random pairs of use histories.

For comparison, ACT-R base-level learning ranks by S_ACT-R = ln Σ_j (t - t_j)^(-0.5): every use ever made keeps a power-law weight that never reaches zero.

## Result 2: how high a steady habit lifts the barrier

A memory used every d days settles at extra = EA_USE / (1 - e^(-d/TAU)) ≈ EA_USE × TAU / d. Checked exactly: 135,751 J/mol for daily use, 68,253 for every 2 days, 45,754 for every 3 days and 20,045 for weekly use. A habit is remembered as strongly as its recent rate, not as its lifetime total.

## Result 3: the switch, in general

Suppose an old memory was used often until a change in life, and from then on a new memory (same cue) is used instead. Write D for the days since the change, E_O for the old memory's weighted count at the change, r_N for the new memory's use rate and δ for the time since the new memory's last use (about half its gap between uses).

**Arrhenius.** The new memory wins when c × E_N(D) - ln δ > c × E_O e^(-D/TAU) - ln D, with E_N(D) ≈ r_N × TAU (1 - e^(-D/TAU)). Because the old side shrinks exponentially, the switch comes after about

  D* ≈ TAU × ln( c E_O / (c E_N + ln(D*/δ)) ),

which grows only with the **logarithm** of how heavily the old memory was used. Since E_O can never exceed (old rate) × TAU, the delay is bounded however long the old habit lasted.

**ACT-R.** The new memory wins when its sum of (t - t_j)^(-0.5) passes the old one's. Long after the change, the old sum is about n_O / √D (n_O = number of old uses) and the new sum about 2 r_N √D, so the switch comes after about

  D* ≈ n_O / (2 r_N),

which grows **in proportion** to how many times the old memory was ever used. (This large-D estimate is an upper estimate: with a daily old habit it runs 17 to 40% above the exact value, and more when the old habit was sparse, because it drops the terms of the most recent uses. The proportional growth is what matters, and the exact values below show it.)

## Result 4: checked on my own example and on a grid

My snippet's story (old office used every other day for 149 days; new office from day 150, every 3 days): the new office first wins on **day 198.25** under my rule (the closed form gives the same day) and on **day 216.25** under ACT-R. The snippet printed "old office" on day 200 and "new office" on day 210, which agrees.

Days from the change until the new memory wins (exact; full table in `checks.json`):

| Old habit | New memory used | Old uses | My rule | ACT-R |
|---|---|---|---|---|
| daily for 60 days | daily | 60 | 28.5 | **21.5** |
| daily for 60 days | every 3 days | 60 | **60.5** | 72.5 |
| daily for 180 days | every 3 days | 180 | **90.5** | 219.5 |
| daily for 365 days | every 3 days | 365 | **99.5** | 453.5 |
| daily for 365 days | weekly | 365 | **133.5** | 1,092.5 |
| every 2 days for 365 days | every 3 days | 183 | **60.5** | 195.5 |
| every 8 days for 365 days | every 3 days | 46 | **12.5** | 24.5 |
| every 8 days for 60 days | daily | 8 | 1.5 | 1.5 |

## What this proves, and what it does not

- **Proved:** my rule is exactly a ranking by c × (uses in about the last 90 days, fading) - ln(days since last use). After a change, it lets go of an old habit within a time that grows with the logarithm of the old habit's size and is bounded by about TAU × ln(...). ACT-R takes a time that grows in proportion to the old habit's total uses: a habit kept twice as long takes about twice as long to give up. This is why my rule pulled ahead of ACT-R in the changing world of my simulation, and why the gap grows with how long and how heavily old memories were used.
- **The other side:** when the old habit was short and the new memory is used often, ACT-R switches as fast or faster (first row of the table). And in a world that does not change, forgetting old use is no advantage, which matches the tie in my stable-world simulation.
- **Not proved:** that real memories behave this way. That needs real records of use, which is the next test.
