# Is Arrhenius memory new? (checked 16 December 2026)

I searched the literature to see which parts of this rule are new. Verdict per part:

| Part of my rule | Verdict | Closest known work |
|---|---|---|
| Forgetting written as an Arrhenius rate, each memory with its own energy barrier | **Unsure, possibly new as a framing.** I found no memory or retrieval model built on k = A e^(-Ea/RT) with a per-memory barrier. Arrhenius kinetics of forgetting in flash memory (bake tests) is standard engineering, not a model of recall. | Yu, Liu and Wu (2018), "Forgetting in order to remember better" (arXiv:1812.05668): a physical model of decay, but from noise and a Gamma function, not Arrhenius |
| The fading count of uses, Σ e^(-(t - t_j)/TAU) | **Known.** It is exactly the CRF value of the LRFU cache policy, with weighting (1/2)^(λx) | Lee, Choi, Kim, Noh, Min, Cho and Kim (2001), "LRFU: a spectrum of policies that subsumes the least recently used and least frequently used policies", IEEE Transactions on Computers 50(12); also browser "frecency" scores |
| Recency and frequency combined from all past uses | **Known.** | Anderson and Schooler (1991), "Reflections of the environment in memory", Psychological Science 2(6); ACT-R base-level learning (Anderson and Lebiere 1998) |
| Memory with several time scales | **Known.** | Mozer, Pashler, Cepeda, Lindsey and Vul (2009), "Predicting the optimal spacing of study: a multiscale context model of memory", NeurIPS |
| Decay that depends on a memory's state at the time of use | **Known in a different form** (decay set by activation at each study, not a relaxing barrier) | Pavlik and Anderson (2005), "Practice and forgetting effects on vocabulary memory: an activation-based model of the spacing effect", Cognitive Science 29(4) |
| **The exact ranking my rule reduces to:** c × (fading count) - ln(time since last use) | **Unsure, possibly new.** I did not find this exact combination: LRFU uses the fading count alone; ACT-R uses a power-law sum. The -ln(time since last use) term is what lifted my rule above the fading count alone on real data (+1.37 points, `real-data-git/`). | |

**Honest summary.** The chemistry framing and the exact derived score look like mine; the ingredients (a fading count of uses, recency and frequency together, several time scales) are well known. On real data the rule is a good recency-frequency rule but not better than a tuned ACT-R. A claim of novelty should name LRFU and ACT-R as the closest relatives and should not claim it beats them.

Searches were made on 16 December 2026 with general web search; a full search of psychology databases was not possible from here, so the "unsure" rows stay unsure.
