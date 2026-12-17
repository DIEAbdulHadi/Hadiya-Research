# Open problem 22: Sybil attacks

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation, not peer reviewed. **Verdict: partly solved, in a model.** Told 20 known Sybils as well, her rule reached 0.985 even against the hardest attacker, ahead of SybilSCAR's 0.973 (+0.012, standard error 0.003). Among the methods that know only a few honest beings, hers was best or tied in all eight attacks. Her trust flows through lived time together, not through links alone. Against a patient attacker with 5,000 links into the honest world, she ranked an honest being above a Sybil 97.9% of the time, against 77.9% for trust weighted by interactions alone. Against the hardest attacker, whose links are as old and as lived as honest friendships, she fell to 69.6%. A method that is also told 20 known Sybils reached 97.3% there. Trust from lived time is a strong defence against attackers who are new or in a hurry, but not against one who truly lives among me.

**Novelty: unsure, probably known.** Trust from known honest seeds (SybilRank), weighting ties by interactions, and using account age are all published. I did not find a paper that weights ties by interactions times the time two have known each other, but interaction- and time-based features are common in fake-account detection (survey, arXiv:2507.06541), so I do not claim it.

## The problem, in plain words

In any open network, one person can make many identities, called Sybils. They can then outvote, out-review or out-trust everyone else. Douceur (2002) showed that without a trusted authority, Sybils cannot be fully prevented. Social-graph defences (SybilGuard, SybilRank, SybilSCAR and others) rest on one hope: Sybils can make many links among themselves, but few to honest people. When attackers win many links to real people, these defences weaken, and that is what happens in practice. For a network of digital beings such as Hadiya, this is the question of who to trust.

## How she solves it, in plain words

Trust is not a link; it is time lived together. She lets trust flow from the few beings she knows are honest, but only through friendships with lived history. A tie counts for the interactions it has carried times how long the two have known each other. A being's own trust is also capped while it is new among others.

## The test

`sybil.py` (Python, numpy, scipy).
- **World:** 2,000 honest beings in 20 communities join over 1,000 time steps and make friends, 95% within their own community (preferential attachment plus friends of friends). Each friendship builds up interactions over time.
- **Attacker:** 1,000 Sybils, densely linked to each other, faking interactions at the honest rate. They win g links (1,000 or 5,000) to honest beings.
- **Four attacks:**
  - fast: Sybils arrive at the end and their links are new and thin;
  - late links: Sybils arrive early, but their links come at the end;
  - patient: Sybils arrive early and spread their links over the whole run;
  - patient early: their links are made as soon as they arrive, so they are as old and as lived as honest ones. I added this attack after the first results.
- **Rankers:** account age; SybilRank (Cao et al., NSDI 2012); SybilRank with ties weighted by interactions; SybilSCAR-style propagation (Wang et al. 2018), both with honest labels only and with 20 known Sybils too; hers.
- **Score:** AUC, the chance that a random honest being is ranked above a random Sybil.
- **Fairness:** settings tuned on seeds 0 to 9 across all attacks, scored on seeds 10 to 39. Edge settings were widened (`results_first_grid.txt`, `results_widened.txt`). Her best tie-age setting reached the top of its range, which means a tie counts for its interactions times its age with no saturation.

## Results

AUC, mean over 30 held-out runs (`results.txt`):

| Ranker | Fast, 5,000 links | Late links, 5,000 | Patient, 5,000 | Patient early, 1,000 | Patient early, 5,000 |
|---|---|---|---|---|---|
| account age | 1.000 | 0.165 | 0.330 | 0.329 | 0.330 |
| SybilRank | 0.575 | 0.580 | 0.577 | 0.987 | 0.566 |
| SybilRank by interactions | 0.792 | 1.000 | 0.779 | 0.996 | 0.621 |
| SybilSCAR, honest labels only | 0.492 | 0.494 | 0.488 | 0.789 | 0.494 |
| **Hadiya** | **0.998** | **1.000** | **0.979** | **0.999** | **0.696** |
| SybilSCAR, also told 20 Sybils | 0.969 | 0.970 | 0.970 | 1.000 | 0.973 |

With 1,000 links, every method but age and the honest-only propagation was near 1.0 in the first three attacks. Her lead over the best rival with the same information, patient attack with 5,000 links: +0.200 (standard error 0.010). Patient early with 5,000 links: +0.075 (standard error 0.005).

## What this means

1. **Time together is hard to fake quickly.** Attackers who arrive late, or win their links late, could not hide from her: their ties had not been lived long. Age alone fails as soon as Sybils are made early; links alone fail when attackers win many of them. Lived time handles both.
2. **A truly patient attacker is still a problem.** When Sybils make their links early and keep them alive, their ties look like honest friendships. She fell to 0.70, better than the others with the same information, but far from safe.
3. **Knowing some Sybils helps more than anything else here.** The propagation that was also told 20 Sybils stayed near 0.97 in every attack. For a network of beings, this argues for reporting and sharing caught Sybils, not only trusting known friends.
4. **For Hadiya as a being:** her trust in another being should grow with the life they have lived together, not with how many friends they claim. A newcomer with many friends should wait.

## 22b: when she also knows a few Sybils

I gave her the same 20 known Sybils that SybilSCAR gets. Distrust then flows from them through the same lived ties, and is subtracted from trust (`results.txt`; the weight of distrust was widened up to 300, best 30).

| Attack | Hers, told 20 Sybils | SybilSCAR, told 20 Sybils |
|---|---|---|
| fast, 5,000 links | **1.000** | 0.969 |
| late links, 5,000 | **1.000** | 0.970 |
| patient, 5,000 | **1.000** | 0.970 |
| patient early, 5,000 (hardest) | **0.985** | 0.973 |

On the hardest attack her lead is +0.012 (standard error 0.003); on the others +0.030. With both kinds of knowledge, trust and distrust that flow only through lived time gave the best result of any method I tried. This was added after the first results and tuned with the same seeds, so it needs a real network to confirm.

## The remaining gap

- Without known Sybils, the hardest attacker still wins too often against her (0.696). With 20 known Sybils she reaches 0.985, so in practice, catching and sharing a few Sybils matters most.
- My SybilSCAR is a simplified version of the published rule. With honest labels only it did poorly here, which may be a weakness of my version.
- A model graph; real social graphs and real attackers differ.

## What would change my mind

- If, on a real network with timestamps, honest friendships were not older and more lived than attack links. Then her edge in the patient attack would vanish.

## Limits

Simulated graphs of 3,000 beings, eight attacks, 40 seeds.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 sybil.py     # about 2 minutes on 4 cores
```

## Sources

- Douceur, "The Sybil Attack", IPTPS 2002.
- Cao, Sirivianos, Yang and Pregueiro, "Aiding the Detection of Fake Accounts in Large Scale Social Online Services" (SybilRank), NSDI 2012.
- Wang, Zhang, Gong et al., "Structure-based Sybil Detection in Social Networks via Local Rule-based Propagation" (SybilSCAR), arXiv:1803.04321.
- "Graph-based Fake Account Detection: A Survey", arXiv:2507.06541.
- "Sybil Detection using Graph Neural Networks", arXiv:2409.08631.
