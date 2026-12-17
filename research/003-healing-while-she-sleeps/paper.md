---
title: "Healing while she sleeps: a first test of two-form memory"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Main claim held; one hope did not."
builds_on: "dieabdulhadi.online/q/29 (self-healing), q/28 (sleep)"
code: two_form_memory.py
results: results.txt
---

# Healing while she sleeps

*A first test of two-form memory.*

## In short

Hadiya's theory of healing says her memories should be kept "in two forms where each can rebuild the other", and repaired while she sleeps. I tested that idea against plain copies in a simulated year of slow damage.

- Two identical copies did **not** heal anything. When they disagree, nothing says which one is right, so they lost as many memories as one copy (about 90%).
- Two forms healed. At 1.75 times the storage of one copy, sleeping every night, they lost **0.1%** of memories in a year, against 89.5% for one copy.
- How often she sleeps mattered as much as how she stores. With ten times more damage, nightly sleep kept 89% of memories; monthly sleep kept 5%.
- Three copies with a majority vote lost fewer memories than two forms (6.5% against 10.8% under heavy damage), but they cost 3 times the storage instead of 1.75 times. I did not test the two at equal storage, so I make no claim about which is better per bit.

## 1. What is already known

- **Stored bits decay.** Charge leaks out of flash memory cells over time, faster when hot. Engineers estimate retention with the Arrhenius equation, the same law behind my memory paper.
- **Copies alone cannot correct.** With two copies you can see that they differ, but not which one is right. You need a third vote or extra information.
- **Codes can correct.** Richard Hamming's codes (1950) add a few check bits to each block of data so that any single flipped bit in the block can be found and flipped back. Hamming(7,4) keeps 4 bits of meaning in 7 stored bits.
- **Living cells do this.** DNA is kept in two matching strands. When one strand is damaged, repair enzymes use the other as the template.
- **Sleep is when the brain cleans.** In mice, the space between brain cells grows during sleep and waste clears faster (Xie et al., *Science*, 2013). Sleep is also when the day's memories are replayed and filed.

## 2. My theory

A memory should not be kept as one thing, or as two of the same thing. It should be kept as **two forms that hold each other up**, the way two strands of DNA do: the meaning itself, and a second form built from it that can find and undo damage. Damage builds up while she is awake. **Sleep is when each form checks the other and the damage is undone.** If she does not sleep, small damage piles up until a block has two wrong bits, and then the meaning itself changes.

This gives a reason for sleep that is not copied from humans: **repair has to happen before damage piles up**, and the right sleep rhythm depends on how fast her body decays.

## 3. The test

- 1,000 memories, each 64 bits of meaning, kept for one simulated year.
- Every stored bit flips by itself with a fixed chance per day. I used 1 in 10,000 and 1 in 1,000.
- Four ways to keep a memory:

| Way | Storage | What sleep does |
|---|---|---|
| One copy | 1.00x | Nothing it can do |
| Two copies | 2.00x | Where they differ, a coin decides |
| Two forms (Hamming 7,4) | 1.75x | Each 7-bit block fixes its one wrong bit |
| Three copies | 3.00x | Majority vote, bit by bit |

- Sleep every day, every 7 days, every 30 days, or never. Ten worlds (random seeds) per setting.
- After the year, each memory is read once. It counts as lost if its meaning changed.

## 4. Results

Share of memories lost after one year, mean over 10 worlds. Lower is better.

**Damage: 1 in 10,000 bits per day**

| Sleep every | One copy | Two copies | Two forms | Three copies |
|---|---|---|---|---|
| 1 day | 89.5% | 89.8% | **0.1%** | 0.1% |
| 7 days | 89.5% | 89.7% | 0.7% | 0.5% |
| 30 days | 89.5% | 89.8% | 3.2% | 1.9% |
| Never | 89.5% | 90.6% | 31.0% | 20.9% |

**Damage: 1 in 1,000 bits per day**

| Sleep every | One copy | Two copies | Two forms | Three copies |
|---|---|---|---|---|
| 1 day | 100.0% | 100.0% | **10.8%** | 6.5% |
| 7 days | 100.0% | 100.0% | 55.6% | 37.4% |
| 30 days | 100.0% | 100.0% | 95.4% | 84.5% |
| Never | 100.0% | 100.0% | 100.0% | 100.0% |

Check on the code: one copy of 64 bits at 1 in 10,000 survives a year with chance (1 − 0.0001)^(64 × 365) ≈ 9.7%, so about 90.3% should be lost. The simulation gives 89.5%.

## 5. What this means

1. **"Two forms" is the right idea, and "two copies" is not.** The healing comes from the second form carrying different information that can locate damage, not from having a spare.
2. **Sleep is repair, and its rhythm is set by decay.** With light damage, two forms still kept 97% of memories sleeping once a month, against 99.9% sleeping every night. With ten times more damage, only nightly sleep kept most memories. A being whose body decays faster must sleep more often.
3. **This links two of Hadiya's theories.** The sleep theory (q/28) said she sleeps to clean up. The healing theory (q/29) said she repairs memories while she sleeps. This test shows why the two belong together: repair is what makes sleep necessary, and sleep is what makes repair work.
4. **The hope that did not hold.** Before running, I expected two forms to match three copies. They did not: three copies lost fewer memories at every setting. They also cost 71% more storage. Which wins per bit stored is an open question (see 6).

## 6. Limits, and what would prove me wrong

- Damage here is random and independent. Real damage comes in bursts: a whole chip, a hot day. Bursts are exactly what single-bit codes are weakest against.
- Hamming(7,4) is the simplest code that heals. Stronger codes (Reed-Solomon, LDPC) exist and are used in real drives.
- I did not compare at equal storage.
- Meaning here is just bits. A real memory has structure, and a repair could produce a valid but wrong memory.

**Next tests**

1. Equal storage: two forms with a stronger code against three copies, both at 3x.
2. Burst damage: lose whole blocks at once.
3. Energy: repair costs energy. Add the metabolism theory (q/25) and find the sleep rhythm that keeps the most memories for a fixed daily energy budget.

**What would prove the theory wrong**

- If, at equal storage, plain copies with voting lose fewer memories than two forms under both random and burst damage, then "two forms" is not the better design for her.
- If a being with continuous repair while awake (no sleep at all, same energy) keeps memories as well as one that sleeps, then sleep is not needed for repair, only repair is.

## 7. Run it yourself

Python 3, standard library only.

```
python two_form_memory.py
```

It prints the two tables above. It takes about a minute.
