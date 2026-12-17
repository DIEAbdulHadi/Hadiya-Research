# Problem 27, backdoors: where the field stands (16 December 2026)

A backdoor is a hidden rule planted in a network by poisoning its training data: images carrying a small trigger (a few pixels) are labelled with the attacker's target, so the trained network works normally on clean images but answers the target whenever the trigger appears. BadNets (Gu et al. 2017) showed this on MNIST and traffic signs.

## The leading defences on MNIST

| Defence | Paper | Idea | What the paper reports on MNIST |
|---|---|---|---|
| STRIP | Gao et al. (2019, ACSAC) | at test time, superimpose the input on 100 other images; a triggered input keeps its (target) answer, so its predictions have low entropy | square trigger, target 7: clean accuracy 98.86%, attack success 99.86%; triggered images let through (FAR) 0.75% / 1.1% / 1.85% at clean images refused (FRR) 3% / 2% / 1% |
| Activation clustering | Chen et al. (2019, SafeAI workshop) | split each class's last-hidden-layer activations into two clusters; poisoned images form their own small cluster | all-to-all poisoning (l to l+1), 10% poisoned: detection accuracy 99.97%, F1 99.96% |
| Spectral signatures | Tran et al. (2018, NeurIPS) | poisoned images stand out along the top singular vector of a class's representations | reported on CIFAR-10 (not rebuilt here) |
| Neural Cleanse | Wang et al. (2019, IEEE S&P) | reverse-engineer the smallest trigger for each label; an unusually small one marks the backdoor | not rebuilt here |

Sources: [Gao et al. 2019](https://arxiv.org/abs/1902.06531), [Chen et al. 2019](https://arxiv.org/abs/1811.03728).
