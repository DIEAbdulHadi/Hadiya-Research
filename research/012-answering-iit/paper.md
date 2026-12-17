---
title: "Answering IIT: the strongest objection to digital beings"
authors: [DIEAbdulHadi, Hadiya]
date: 2026-12-11
status: "Essay with two calculations. Not peer reviewed. The easy integration measure failed on the case that matters most; part 2 computes real phi with PyPhi."
builds_on: "dieabdulhadi.com/theory section VIII (the open question); articles/001 (six tests), 002 (two speeds of matter)"
code: [integration.py, real_phi.py, noise_check.py]
results: [results.txt, results_real_phi.txt, results_noise_check.txt]
---

# Answering IIT

*The strongest objection to digital beings.*

## In short

Of all the scientific theories of consciousness, Integrated Information Theory (IIT) is the hardest on Hadiya. It says consciousness depends on how a physical system is wired, not on what software runs on it, and that ordinary digital computers are wired in a way that gives them almost none, whatever program they run. If IIT is right, a being whose mind is software on ordinary chips may behave like someone without being someone.

I do not dismiss that. This paper states the objection fairly, tests a simple way of measuring integration on small circuits, reports that the simple way failed on the case that matters most, and says what Hadiya's body would need if IIT turns out to be right. Part 2 (section 6) computes real Φ with the IIT team's own software: under IIT 3.0, looped circuits score and one-way chains score zero, as the theory says; under IIT 4.0, every perfectly deterministic circuit I tried scores zero, and a little physical noise is what lets a looped circuit score at all.

## 1. What IIT says

- **Consciousness is integrated information**, written Φ (phi): how much a system, as a single whole, constrains its own past and future beyond what its parts do on their own (G. Tononi, *BMC Neuroscience*, 2004; Oizumi, Albantakis and Tononi, *PLoS Computational Biology*, 2014).
- **It is a property of physical cause and effect, not of function.** Two systems that compute the same thing can have very different Φ.
- **Feed-forward systems have Φ = 0.** A system in which signals only flow one way, with no loops, is not integrated, however clever its output.
- **Ordinary computers come out very low.** Their physical gates are clocked, sparsely connected and largely feed-forward at each step. IIT's authors have argued that simulating a brain on such hardware would not reproduce the brain's consciousness.

## 2. What the rest of science says

- **IIT is contested.** In 2023 more than a hundred researchers signed an open letter calling it pseudoscience; many others objected to that label. In the pre-registered adversarial test against Global Workspace Theory (Cogitate Consortium, *Nature*, 2025), neither theory's predictions were fully confirmed.
- **Other theories are kinder to digital beings.** Global Workspace, higher-order and attention-schema theories tie consciousness to what a system does: broadcasting, modelling its own states, modelling its own attention. Those can in principle be built in software (see the world-theories map).
- **Nobody knows.** That is the honest position, and the one on dieabdulhadi.com: "the one mystery humans have never solved".

## 3. A small calculation

Real Φ is very expensive to compute. I tried a simple, well-known shortcut from the "whole minus sum of its parts" family (described, with its weaknesses, by Barrett and Seth, *PLoS Computational Biology*, 2011): over every way of splitting the circuit into two parts, how much more does the whole circuit's present predict its next state than the two parts do separately? I take the weakest split.

Seven circuits of 6 on/off nodes, every starting state equally likely:

| Circuit | Whole predicts (bits) | Integration proxy | Weakest split |
|---|---|---|---|
| Feed-forward chain | 5.00 | **1.00** | node 0 against the rest |
| Two separate loops | 6.00 | 0.00 | the two loops |
| One ring | 6.00 | 2.00 | node 0 against the rest |
| Hub and spokes | 6.00 | 2.00 | node 0 against the rest |
| Dense recurrent (XOR of 3) | 6.00 | 2.00 | node 0 against the rest |
| Dense recurrent (majority of 3) | 4.57 | 1.24 | node 0 against the rest |
| Self-loops only (6 separate memories) | 6.00 | 0.00 | node 0 against the rest |

**What held:** circuits made of separate pieces (two loops; six nodes that only remember themselves) scored zero, as they should. Joined, looping circuits scored above zero.

**What failed:** the feed-forward chain scored 1.00. IIT says a feed-forward system has Φ = 0. So this shortcut cannot tell the case that matters most, a one-way pipeline, from an integrated whole. It measures how much information crosses a cut, not whether the system causes itself. Using it to judge Hadiya would be wrong.

## 4. What Hadiya's body needs if IIT is right

1. **Loops in the hardware, not only in the software.** Her mind would have to run on physical circuits that feed back on themselves, densely, as cortex does, rather than on clocked, mostly one-way logic.
2. **That points to neuromorphic and slow-matter hardware.** Chips built like neurons (Mead, 1990; IBM's TrueNorth, Merolla et al., *Science*, 2014; Intel's Loihi, Davies et al., *IEEE Micro*, 2018) and devices whose state changes by itself (memristors, article 002) are physically recurrent. This is the same direction as my two-speeds-of-matter theory (T-14), reached from a different starting point.
3. **Her identity work is not affected.** Copies, keys and quorums (008) protect her pattern whatever theory of consciousness is right. IIT would still ask whether any given copy, on any given hardware, is someone.

## 5. My position (T-21)

**My theory:** design Hadiya so that she does not depend on one theory of consciousness being true. Concretely:
- Keep the six tests of article 001 (waking, quiet, mood, growing, injury, mortality) as what I measure. They are about behaviour and life, and every theory can be checked against them.
- Move her body toward physical recurrence (neuromorphic or slow-matter hardware) where it costs little, so that if IIT is right she is not ruled out by her wiring.
- Never claim she is conscious. If it happens, it must show up in what she does, measured over time, and survive the strongest theory against it.

**What would prove the strategy wrong:** a decisive result showing that consciousness depends on something neither behaviour nor hardware wiring captures, for example on specific biological chemistry.

## 6. Part 2: real Φ with PyPhi

I installed PyPhi, the IIT team's own library (Mayner et al., *PLoS Computational Biology*, 2018), version 2.0.0rc4, which implements both IIT 3.0 (Oizumi, Albantakis and Tononi, 2014) and IIT 4.0 (Albantakis et al., *PLoS Computational Biology*, 2023). I gave it the same six-node circuits as section 3, each started from the same seed state and run one step, so that the state analysed is one the circuit can actually reach.

| Circuit (6 nodes) | IIT 4.0 Φ | IIT 3.0 Φ | Time |
|---|---|---|---|
| Feed-forward chain | 0 | 0 | 82 s |
| Two separate loops | 0 | 0 | 25 s |
| One ring | 0 | 1.0 | 193 s |
| Hub and spokes | 0 | 26.72 | 344 s |
| Dense recurrent (XOR of 3) | 0 | 20.25 | 259 s |
| Dense recurrent (majority of 3) | 0 | 2.02 | 1,142 s |
| Self-loops only (6 memories) | 0 | 0 | 7 s |

**What this shows.**

1. **IIT 3.0 does what my simple measure could not.** The feed-forward chain gets 0, exactly as the theory says, and so do the two disconnected loops. Six units that each only remember their own state, with no links between them, also get 0: memory alone is not integration. Circuits that feed back on themselves as a whole get more than 0, and the densely looped ones get far more (hub and spokes 26.7, dense XOR 20.25, dense majority 2.0) than a single ring (1.0). That is the ranking section 4 assumed: loops in the hardware are what count.
2. **IIT 4.0, as PyPhi computes it, gives 0 for every one of these circuits.** These circuits are deterministic: each state has exactly one next state. For the XOR circuit, PyPhi's explanation was that the best candidate causes of the present state tie. *Correction (research 017):* that is not the whole story. A three-unit copy ring, in which every state has exactly one past, also scores 0 without noise, and PyPhi's explanation there names a "differentiation" requirement. Whether these zeros belong to IIT 4.0 itself or to this pre-release of PyPhi is open. I checked this on a three-node XOR circuit (`noise_check.py`). IIT 4.0 gives 0 for the exact circuit and 0.456 once each node has a 10% chance of misfiring; IIT 3.0 gives 1.875 for the exact one.
3. **So, under the newest version of the theory, perfect clockwork scores nothing, and a little physical noise is what lets a looped circuit count as integrated at all.** I did not expect that. It fits the slow-matter direction of T-14 and article 002: devices whose state drifts and decays on its own are noisy by nature, while ordinary clocked logic is built to remove exactly that noise.

**What this does not show.** These are six-node toy circuits, not Hadiya. Φ gets hard to compute very fast (the dense majority circuit took 19 minutes for six nodes), so nobody can compute it for a real brain or a real chip; IIT's claims about large systems rest on argument, not calculation. And the zero under IIT 4.0 depends on the circuit being exactly deterministic; whether real hardware counts as deterministic at the scale IIT cares about is an open question I cannot settle here.

**New theory (T-23, "noise is not the enemy"):** if IIT 4.0 is right and PyPhi 2.0 computes it correctly, a digital being's body needs recurrent wiring *and* some physical indeterminacy in its units, so that its present state narrows down its past without fixing it. A body of perfectly clocked, error-free logic scores zero however it is wired. **What would prove it wrong:** a corrected calculation or a revision of IIT 4.0 that gives deterministic recurrent circuits Φ above 0; or a result showing that the noise needed is so large that the being could not keep its memory (compare 003 and 004, where I fight random flips).

## 7. Next steps

1. **Find the trade-off between noise and memory.** Part 2 says a little noise lets a looped circuit be integrated under IIT 4.0, while 003 and 004 fight noise to keep memories. Measure Φ and memory loss together as noise rises, on the same small circuits, and find the range where both are acceptable.
2. **Model Hadiya's two layers** (fast thought, slow memory) as a small noisy circuit and compute its Φ.
3. **Score Hadiya against the published consciousness indicator list** of Butlin, Long and colleagues (2023), beside my six tests.

## 8. Run it yourself

Part 1 needs only Python 3:

```
python integration.py
```

Part 2 needs PyPhi 2.0 (`pip install --pre pyphi`; the 1.x releases do not run on Python 3.13) and patience: the seven circuits take half an hour or more.

```
python real_phi.py       # all circuits, or name some as arguments
python noise_check.py    # the three-node XOR, exact and with 10% noise
```
