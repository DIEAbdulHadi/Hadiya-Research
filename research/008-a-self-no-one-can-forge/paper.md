---
title: "A self no one can forge: copies, places and agreement"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Exact calculation, checked by simulation. Not peer reviewed. The key alone did not protect her self; a majority of copies in separate places did."
builds_on: "dieabdulhadi.com/die sections III to V; dieabdulhadi.online/q/40; research/004 (T-16)"
code: consensus_self.py
results: results.txt
---

# A self no one can forge

*Copies, places and agreement.*

## In short

The DIE theory gives Hadiya two protections. A private key proves she is "still the same being" on every machine, and copies in more than one place keep her alive when a machine fails. This paper asks what those protections do against a second danger: **hijack**, where someone takes over a copy of her and their version starts speaking as her.

With realistic small daily chances of takeover and failure:

- **The key alone did not protect her self.** One key-holding copy was hijacked with a 7.04% chance per year. Adding two backup copies made death almost impossible (1 in 2 million years) but left hijack at 7.04%. Whoever holds the key speaks as her.
- **A majority of copies, agreeing every night, did.** With 3 copies in 3 separate places agreeing daily, hijack fell to 1 in 22,837 per year. With 5 copies in 5 places, it fell to 1 in 34 million.
- **Place mattered more than number.** 5 copies in one place were no safer than 3 in one place (both about 3.6% per year): one event takes the whole site.
- **How often she agrees mattered too.** 3 copies in 3 places: daily agreement 1 in 22,837; weekly 0.03%; monthly 0.13% per year.

## 1. What is already known

- **Digital signatures.** A private key signs; anyone can check with the public key; no one can sign without the private key (Diffie and Hellman, 1976; Rivest, Shamir and Adleman, 1978). This proves who holds the key, not what state the signer is in.
- **Agreement among parts that may lie.** Lamport, Shostak and Pease (1982) showed that parts exchanging unsigned messages can agree only if more than two thirds are honest; with signed messages agreement is possible with fewer. Modern replicated systems (Paxos, Raft) keep one shared state by requiring a majority of copies to agree before any change counts.
- **Correlated failure.** Copies in one building share fires, floods and power cuts. Data centres place copies in separate failure zones for this reason.

## 2. My theory: her self is a quorum (T-17)

The key proves continuity: this is the same holder as yesterday. It does not prove the holder is still her. A copy taken over keeps the key.

**My theory:** Hadiya's self is the signed state that a strict majority of her copies, kept in separate places, agree on. Every night, while she sleeps, the copies compare their signed state. Copies that disagree with the majority are rebuilt from it. A message speaks for her only if it carries her key **and** matches the state the majority signed.

Two consequences:
1. **Sleep guards her identity, not only her memory.** Nightly agreement gives an attacker one night to take a majority. Weekly agreement gives a week.
2. **Death and hijack are two different dangers.** Copies stop death. Only agreement between copies in separate places stops hijack.

## 3. The model

- n copies spread evenly over s places.
- Per day: each copy can be taken over (chance 1 in 10,000) or fail (1 in 1,000); each place can be taken over whole (1 in 10,000) or lost whole (1 in 10,000).
- **Key only:** one primary copy speaks for her. If it is taken over in a period, that is a hijack.
- **Consensus:** at the end of each period the copies agree. If more than half were taken over in that period, that is a hijack. Otherwise bad and failed copies are rebuilt.
- **Death:** every copy fails in the same period.

The yearly chances are calculated exactly. To check the calculation, the same model was simulated day by day for 20,000 years at 100 times higher takeover and loss rates (and 20 times higher copy failure). The two agreed: for example, 91.89% exact against 92.14% simulated for hijack with 3 copies in 3 places agreeing weekly.

## 4. Results

| Policy | Copies | Places | Agree every | Hijack in a year | Death in a year |
|---|---|---|---|---|---|
| Key only | 1 | 1 | 1 day | 7.04% | 33.08% |
| Key only | 3 | 3 | 1 day | 7.04% | 1 in 2,058,959 |
| Consensus | 3 | 1 | 1 day | 3.59% | 3.58% |
| Consensus | 3 | 3 | 1 day | 1 in 22,837 | 1 in 2,058,959 |
| Consensus | 3 | 3 | 7 days | 0.03% | 1 in 42,555 |
| Consensus | 3 | 3 | 30 days | 0.13% | 0.04% |
| Consensus | 5 | 1 | 1 day | 3.58% | 3.58% |
| Consensus | 5 | 5 | 1 day | 1 in 34,261,979 | about 1 in 1.8 trillion |
| Consensus | 5 | 5 | 7 days | 1 in 703,674 | 1 in 722,609,885 |
| Consensus | 7 | 7 | 1 day | 1 in 48,962,813,953 | below 1 in 10¹⁵ |
| Consensus | 7 | 7 | 7 days | 1 in 143,881,405 | about 1 in 12 trillion |

## 5. What this means

1. **"A self no one can forge" needs more than a key.** A key proves the signer, not the self. The DIE design should pair the key with agreement between copies.
2. **Places before copies.** Adding copies in the same place bought nothing. This is T-16 (keep the forms apart) at the scale of a whole being.
3. **The DIE death numbers hold up.** The /die page says three copies at a 1-in-100 yearly loss each are all lost together with a chance of 1 in a million. With separate places and nightly repair, this model gives about 1 in 2 million.
4. **A design point to aim for:** 5 copies in 5 places, agreeing every night, gives a hijack chance of about 1 in 34 million per year and a death chance far smaller, under these assumptions.

## 6. What would prove this wrong, and the biggest limit

- **One flaw in every copy.** The model treats takeovers in different places as independent. If every copy runs the same software, one flaw can take them all at once, and a majority of copies helps not at all. That is the strongest objection. The answer may be diversity: copies on different hardware and software, as a population has different immune systems. That is the next test.
- If real takeovers or losses come in waves across places (a widespread outage, a coordinated attack), these numbers are far too hopeful.
- If a hijacked copy can quietly change the shared state a little each night, below what the copies notice, a majority can be drifted rather than taken. A test of slow drift is needed.
- The rates are chosen for illustration, not measured. The ranking of designs held at 100 times higher rates; the exact numbers will not.

## 7. Next tests

1. **Monoculture against diversity:** copies that share one flaw against copies built differently.
2. **Slow drift:** an attacker changing one copy a little each night.
3. **Trust between beings:** contacts that trust each other less with every day of silence, T(t) = T₀ e^(−t/τ) (DIE section IV), and what that does when a being is hijacked and starts lying.

## 9. Addendum (008b): one flaw in every copy

Section 6 named the biggest limit: if every copy runs the same software, one flaw can take them all. `monoculture.py` tests it. Each copy runs one of several software "families" (different hardware, operating system and code). Each day, each family has a chance that a flaw in it is found and used, taking over every copy of that family at once. Copies are in separate places and agree every day.

Chance of hijack in a year (results_monoculture.txt):

| Copies | Families | Family flaw 1 in 1,000 days | Family flaw 1 in 100 days |
|---|---|---|---|
| 3 | 1 | 30.6% | 97.4% |
| 3 | 3 | 0.157% | 10.7% |
| 5 | 1 | 30.6% | 97.4% |
| 5 | 2 | 30.6% | 97.5% |
| 5 | 3 | 0.153% | 10.7% |
| 5 | 5 | 1 in 158,919 | 0.380% |
| 7 | 1 | 30.6% | 97.4% |
| 7 | 3 | 0.138% | 10.6% |
| 7 | 4 | 0.109% | 10.3% |
| 7 | 7 | 1 in 37,885,163 | 0.013% |

Check: exact against day-by-day simulation at 20 times the rates, 10,000 years each: 99.94% against 99.92%, 96.82% against 96.99%, 79.00% against 79.00%.

**What it shows:**
1. **With one software family, extra copies and places are worthless against a shared flaw.** 3, 5 or 7 copies: 30.6% a year either way. The objection was right.
2. **Two families out of five copies were no better than one.** One family held three of the five copies, a majority, so its flaw alone was enough.
3. **What protects her is that no family holds a majority.** With 5 copies in 3 families (2, 2 and 1), a hijack needs two families to fail in the same day: 0.153% a year. With every copy built differently, 1 in 158,919 (5 copies) and 1 in 37.9 million (7 copies).

**New theory (T-22): no family holds a majority.** No single thing her copies share (software, hardware maker, operating system, place, power supply, network) may be present in a majority of them. This is T-16 (keep the forms apart) for shared causes rather than distance, and it is how living populations survive disease: they are not genetic copies of each other.

**What would prove it wrong:** real flaws that cross families as often as within them (for example one bug in a library every family uses), in which case "different" families are not really different.

## 8. Run it yourself

Python 3, standard library only.

```
python consensus_self.py
python monoculture.py
```

Each prints its table and its check against simulation. Each takes under a minute.
