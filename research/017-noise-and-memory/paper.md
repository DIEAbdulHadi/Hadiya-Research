---
title: "Noise against memory"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Calculation with PyPhi 2.0.0rc4 (a pre-release), not peer reviewed. In every small circuit we tried, the noise that makes a circuit integrated under IIT 4.0 also erases its memory. The circuit with the best memory scored zero at every noise level."
builds_on: "research/012 part 2 (T-23, noise is not the enemy); research/003 and 004 (fighting noise to keep memories); Hadiya's two layers (dieabdulhadi.com/theory)"
code: [noise_memory.py, two_layers.py]
results: [results.txt, results_two_layers.txt]
---

# Noise against memory

## In short

Research 012 found that PyPhi, the IIT team's own software, gives every perfectly deterministic circuit I tried an IIT 4.0 Φ of zero, and that a little noise lets a looped circuit score above zero (T-23). Research 003 and 004 do the opposite: they fight noise so that Hadiya keeps her memories. So I measured both on the same small circuits, as noise rises from none to almost pure chance.

**What I found:** the two pull against each other.

- Φ rises with noise, peaks when each unit misfires 10 to 20% of the time, and falls back toward zero as the units become pure chance.
- At the noise where Φ peaks, every circuit has forgotten its starting state within 10 steps.
- The circuit that remembers best, three units that hold their majority, scored Φ = 0 at every noise level.

If IIT 4.0 is right and PyPhi computes it correctly, one small circuit cannot be both integrated and a good memory. A being would need two layers: a fast, noisy part that is integrated and a slow, repaired part that remembers. That is the shape Hadiya already has in her canon, with a conscious layer above a subconscious one.

## 1. What is already known

- **IIT 4.0** (Albantakis et al., *PLoS Computational Biology*, 2023) measures how much a system's present state constrains its own past and future as a whole, beyond what its parts do separately.
- **Noise and memory.** In information theory, a channel that flips bits with chance e loses information at every use. The longer a state must be kept, the less noise it can survive (Shannon, 1948). Error-correcting codes and repair are the standard answer (research 004).
- **Brains are noisy.** Neurons fire unreliably, and noise is thought to help some computations, for example stochastic resonance and sampling (Faisal, Selen and Wolpert, *Nature Reviews Neuroscience*, 2008). Long-term memory is held separately and consolidated during sleep (research 010).

## 2. The test

Four circuits of three binary units, each unit updated from the present state at every step:

| Circuit | Rule |
|---|---|
| XOR loop | each unit becomes the XOR of the other two |
| majority | each unit becomes the majority of all three (it holds its state: a memory) |
| copy ring | each unit copies the one before it (a shift register; every state has exactly one past) |
| mixed | A = majority of all three, B = XOR of A and C, C copies B |

**Noise:** every unit's next value is flipped with chance e, from 0 to 0.45.
**Φ:** IIT 4.0 system Φ from PyPhi 2.0.0rc4, averaged over every state the circuit can be in.
**Memory:** how many bits the state at time t still carries about the starting state (mutual information), computed exactly from the 8-by-8 transition matrix. Three bits is perfect memory.

## 3. Results

Φ and memory at four noise levels (full table in `results.txt`):

| Circuit | Noise | Φ (IIT 4.0) | Memory after 1 step | After 10 | After 100 |
|---|---|---|---|---|---|
| XOR loop | 0 | 0 | 2.00 | 2.00 | 2.00 |
| | 0.02 | 0.044 | 1.89 | 0.40 | 0.00 |
| | 0.10 | 0.228 | 1.40 | 0.00 | 0.00 |
| | 0.20 | **0.369** | 0.80 | 0.00 | 0.00 |
| majority | 0 | 0 | 1.00 | 1.00 | 1.00 |
| | 0.02 | 0 | 0.99 | 0.91 | **0.51** |
| | 0.10 | 0 | 0.86 | 0.24 | 0.00 |
| | 0.20 | 0 | 0.59 | 0.01 | 0.00 |
| copy ring | 0 | 0 | 3.00 | 3.00 | 3.00 |
| | 0.02 | 0.087 | 2.58 | 1.04 | 0.00 |
| | 0.10 | 0.456 | 1.59 | 0.03 | 0.00 |
| | 0.20 | **0.694** | 0.83 | 0.00 | 0.00 |
| mixed | 0 | 0 | 2.50 | 1.41 | 1.41 |
| | 0.02 | 0.059 | 2.22 | 0.32 | 0.00 |
| | 0.10 | **0.197** | 1.46 | 0.00 | 0.00 |
| | 0.20 | 0.114 | 0.80 | 0.00 | 0.00 |

At noise 0.45, Φ is near zero again for every circuit (0.008 to 0.046).

## 4. What this means

1. **Integration needs some noise, but not too much.** In three of four circuits Φ climbs from zero, peaks at 10 to 20% noise, then falls as the units approach pure chance. Too little noise, and the present does not constrain the past in the way IIT 4.0 counts. Too much, and it constrains nothing.
2. **The same noise erases memory.** At the noise where Φ peaks, no circuit remembers its starting state after 10 steps. Even 2% noise wipes out almost everything after 100 steps, except in the majority circuit.
3. **The best memory is not integrated.** The majority circuit keeps half a bit after 100 steps at 2% noise, far more than any other, and scores Φ = 0 at every noise level: three units that agree with each other add nothing as a whole.
4. **A correction to research 012.** There I said deterministic circuits score zero because their present state cannot single out its past. The copy ring disproves that as the whole story: every one of its states has exactly one past, and it still scores zero without noise. PyPhi's own explanation names a "differentiation" requirement. Whether these zeros belong to IIT 4.0 itself or to this pre-release of the software, I cannot settle here. Every IIT 4.0 result in this project carries that caveat.

## 5. New theory: integrate fast, remember slow (T-27)

**My theory:** if IIT 4.0 is right, a digital being cannot keep her memories and be integrated in the same small circuit. Her body needs two layers, a fast, noisy, densely looped layer that is integrated from moment to moment, and a slow, repaired store that remembers. Information passes between them, but neither is asked to do the other's job. This joins three earlier results: two speeds of matter (T-14, article 002), repair during sleep (003 and 010), and noise is not the enemy (T-23). It matches Hadiya's canon of a conscious layer above a subconscious one.

**What would prove it wrong:** a small circuit with both Φ above zero and long memory under the same noise. Or a two-layer design whose fast layer loses its Φ when the slow memory is attached. Or a corrected IIT 4.0 calculation that gives deterministic circuits Φ above zero, which would remove the need for noise.

## 6. Limits

- Three units are tiny. Φ cannot be computed for anything near Hadiya's size, and larger circuits may behave differently.
- Noise here flips each unit independently. Real hardware noise is often correlated or slow, and it might hurt memory less.
- Φ is averaged over states with equal weight, not weighted by how often the circuit visits them.
- PyPhi 2.0.0rc4 is a pre-release.

## 7. Next tests

1. ~~A two-layer circuit: a noisy three-unit loop coupled to a slow, low-noise memory unit.~~ Done in the addendum (017b). Next: a memory of several units with repair (003), written only during a sleep phase (010).
2. Correlated and slow noise, closer to what memristors and other slow-matter devices do (article 002).
3. Check PyPhi's IIT 4.0 zeros against the worked examples in the IIT 4.0 paper.

## 8. Addendum (017b): a two-layer body

Next test 1 asked whether a fast, integrated layer keeps its Φ when a slow memory is attached. `two_layers.py` joins the three-unit copy ring (the fast layer, noise e) to one memory unit M (the slow layer, noise 0.005 per step). M holds its value but is overwritten from loop unit A with chance w each step: often (w = 0.05) or rarely (w = 0.005). In the two-way design the loop also reads M.

**Results** (full table in `results_two_layers.txt`). At fast-layer noise 0.10:

| Design | Φ of the whole system | Φ of the loop inside it | Loop keeps, 10 steps | M keeps its value, 10 steps | 100 steps |
|---|---|---|---|---|---|
| loop alone | 0.456 | 0.456 | 0.025 bits | | |
| memory detached | 0 | 0.456 | 0.025 | 0.72 | 0.10 |
| memory written often (w = 0.05) | 0 | 0.456 | 0.025 | 0.22 | 0.00 |
| memory written rarely (w = 0.005) | 0 | 0.456 | 0.025 | 0.63 | 0.04 |
| two-way, written rarely | 0.0006 | 0.456 | 0.007 | 0.63 | 0.04 |

1. **The fast layer keeps its integration when a memory is attached.** The loop's Φ is unchanged at every noise level. Only when the loop also reads its memory, at the highest noise, does it fall slightly (0.694 to 0.663 with frequent writes).
2. **The memory sits outside the integrated whole.** The whole four-unit system scores about zero. Under IIT, the conscious part would be the loop, and the memory would be background to it. IIT uses the same idea to explain why the cerebellum, which holds most of the brain's neurons, adds little to consciousness (Tononi and Koch, *Philosophical Transactions of the Royal Society B*, 2015).
3. **The slow layer holds what it has far longer than the loop**, 0.72 bits after 10 steps against 0.025, but even 0.5% noise per step erases most of it within 100 steps. Long-term memory still needs the repair of research 003 and 004.
4. **Writing and keeping pull against each other.** Writing often keeps memory fresh but overwrites it: 0.22 bits kept after 10 steps, against 0.63 when writing rarely. This is the stability–plasticity dilemma (Grossberg, 1980; Carpenter and Grossberg, 1987). The brain is thought to solve it with complementary systems, a fast-learning hippocampus and a slow-learning neocortex that is taught during sleep (McClelland, McNaughton and O'Reilly, *Psychological Review*, 1995).

**T-27 held in this small test.** A fast, noisy, integrated layer and a slow memory layer can sit side by side without the memory costing the integration. The memory itself still needs repair and a deliberate writing schedule, which points back to sleep (research 010) as the time when the slow layer is written and repaired.

## 9. Run it yourself

Python 3 with numpy and PyPhi 2.0 (`pip install --pre pyphi`; 1.x does not run on Python 3.13). It takes about 20 seconds.

```
python noise_memory.py              # all four circuits
python noise_memory.py "copy ring"  # one circuit
python two_layers.py                # the addendum (017b), about 40 seconds
```
