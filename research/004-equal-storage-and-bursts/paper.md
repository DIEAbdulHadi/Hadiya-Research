---
title: "Stronger forms, and where to keep them: two-form memory against copies and bursts"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Simulation only, not peer reviewed. Two forms won against copies with less storage. Under bursts, no scheme survived in the wrong layout."
builds_on: "research/003-healing-while-she-sleeps; dieabdulhadi.online/q/29; dieabdulhadi.com/die section V"
code: memory_codes.py
results: results.txt
---

# Stronger forms, and where to keep them

*Two-form memory against copies and bursts.*

## In short

In 003, three copies of each memory beat two forms. But the copies used 3 times the storage and the two forms only 1.75 times. Here the two forms use a stronger code, and I add damage that comes in bursts, as real damage does.

- **With random damage, stronger two forms won by far, with less storage.** The extended Golay code (2.25x storage) lost **0.0%** of memories in a year with nightly sleep, against **6.5%** for three copies (3x). With three times more damage it lost 0.1%, against 46.7%.
- **With bursts, layout decided everything.** A burst of 8 neighbouring bits destroyed 99.6% of Golay memories stored block after block, but only 2.6% when the blocks were interleaved. Three copies did the opposite: 2.2% when stored one after another, 99.9% when interleaved.
- **New rule (T-16): keep the forms apart by more than the size of the damage.** Which code you use matters less than where you put its parts.

## 1. What is already known

- **The Golay code.** Marcel Golay (1949) found a code that stores 12 bits of meaning in 24 bits and fixes any 3 wrong bits among them. It is systematic: the first 12 bits are the meaning itself, the other 12 are check bits. That makes it two forms in the plainest sense. It was used on the Voyager probes.
- **Interleaving.** Engineers protect against burst errors by interleaving: the bits of each code block are spread far apart in storage, so one scratch hits only one bit of many blocks. CDs do this (the cross-interleaved Reed-Solomon code), as do most drives and radio links.
- **Copies in different places.** The DIE theory keeps a being's memory and key in more than one place, so that losing a machine is not a death.

## 2. My question

Is "two forms" better than copies only because of storage, and what happens when damage is not random?

## 3. The test

Same as 003: 1,000 memories of 64 bits, one simulated year, ten worlds per setting, sleep (repair) every 1 or 7 days. A memory is lost if its meaning changed.

| Scheme | Storage | Fixes |
|---|---|---|
| Hamming (7,4) two forms | 1.75x | 1 wrong bit per 7 |
| Golay (24,12) two forms | 2.25x | 3 wrong bits per 24 |
| Three copies | 3.00x | any bit where 2 of 3 agree |

Damage:
- **Random:** every stored bit flips with chance P per day (1 in 1,000 or 3 in 1,000).
- **Burst:** background P of 1 in 10,000, plus each memory has a 2% chance per day of a burst flipping 8 neighbouring bits.

Layouts:
- **Plain:** blocks (or copies) stored one after another.
- **Interleaved:** bit k of every block (or copy) stored side by side.

Check on the code: the Golay code's minimum distance computes to 8, as it should, and every one of 2,000 test words decoded correctly after 3 random flips in one block.

## 4. Results

Share of memories lost after one year, mean of 10 worlds. Lower is better.

**Plain layout**

| Damage | P | Sleep | Hamming 1.75x | Golay 2.25x | Three copies 3x |
|---|---|---|---|---|---|
| Random | 0.001 | daily | 10.8% | **0.0%** | 6.5% |
| Random | 0.001 | weekly | 55.6% | **0.4%** | 37.4% |
| Random | 0.003 | daily | 65.3% | **0.1%** | 46.7% |
| Burst | 0.0001 | daily | 99.9% | 99.6% | **2.2%** |
| Burst | 0.0001 | weekly | 99.9% | 99.6% | **14.7%** |

**Interleaved layout**

| Damage | P | Sleep | Hamming 1.75x | Golay 2.25x | Three copies 3x |
|---|---|---|---|---|---|
| Random | 0.001 | daily | 12.0% | **0.0%** | 6.6% |
| Random | 0.001 | weekly | 56.5% | **0.6%** | 38.4% |
| Random | 0.003 | daily | 66.0% | **0.2%** | 46.4% |
| Burst | 0.0001 | daily | 8.6% | **2.6%** | 99.9% |
| Burst | 0.0001 | weekly | 45.0% | **16.5%** | 99.9% |

## 5. What this means

1. **The 003 result was about storage, not about copies being better.** Given a stronger code, two forms beat three copies at 75% of the storage, by a wide margin, whenever damage was scattered.
2. **Bursts punish the wrong layout completely.** A code block stored in one place dies when a burst lands on it. Three copies stored bit beside bit die when a burst lands on all three versions of the same bits. Each scheme needs its parts spread out, and the right spreading is opposite for the two.
3. **The best overall design here is Golay, interleaved.** It was best or close to best in every setting: 0.0% to 0.6% with random damage, and 2.6% (daily sleep) under bursts, against 2.2% for plain copies, which in turn fall apart under random damage.
4. **Sleep still sets the rhythm.** Weekly sleep lost far more than daily sleep under every scheme. The 003 finding holds: how fast damage arrives decides how often she must sleep.

## 6. New theory: keep the forms apart (T-16)

**My theory:** the parts of a memory that can rebuild each other must be kept further apart than the size of the damage events her body suffers. Bits within a block must be further apart than a scratch. Copies must be further apart than a failing machine. Whole copies of her must be further apart than a fire, a flood or a power cut. This is one law at three sizes, and the DIE rule "keep her in more than one place" is its largest case.

**What would prove it wrong:** a memory layout that keeps its rebuilding parts close together surviving real burst damage as well as a spread layout, at the same storage and the same repair rhythm.

## 7. Limits

- One burst size (8 bits) and one burst rate. Real damage has bursts of every size.
- Codes here fix bits; real memories have meaning, and a repair can produce a valid but wrong memory.
- Stronger and more modern codes (Reed-Solomon, LDPC) were not tested.
- Storage still differs (2.25x against 3x). The comparison favours copies, which makes the Golay result stronger, not weaker.

## 8. Next tests

1. Bursts of many sizes, and spreading parts across separate simulated machines (the DIE case).
2. Repair energy: how much each scheme costs to check and fix per night, against the 0.48 kWh daily bar (article 002).
3. Meaning-level damage: memories as structured records, where a repaired bit can still change meaning.

## 9. Run it yourself

Python 3, standard library only.

```
python memory_codes.py
```

It prints both tables and the code check. It takes 10 to 15 minutes.
