# Problem 23, poisoned peers: where the field stands (16 December 2026)

In federated learning many clients train one shared model without sending their data; the server combines their updates. Some clients may be malicious and send updates crafted to wreck the model or plant a backdoor. A Byzantine-robust combiner has to keep the model good anyway.

## The leading methods

| Method | Paper | Idea |
|---|---|---|
| FedAvg | McMahan et al. (2017) | average the updates (not robust) |
| Krum | Blanchard et al. (2017, NeurIPS) | pick the update closest to its neighbours |
| Trimmed mean, median | Yin et al. (2018, ICML) | per coordinate, drop the extremes or take the median |
| FLTrust | Cao et al. (2021, NDSS) | the server keeps 100 clean examples, computes its own update, and trusts each client by the cosine similarity of its update to the server's, after rescaling every update to the server's length |

## The attacks

| Attack | Paper |
|---|---|
| Label flipping (l to 9 - l) | used by Fang et al. (2020) and Cao et al. (2021) |
| Krum attack, Trim attack (full knowledge, crafted against a combiner) | Fang et al. (2020, USENIX Security), "Local Model Poisoning Attacks to Byzantine-Robust Federated Learning" |
| Scaling (a backdoor, scaled up) | Bagdasaryan et al. (2020, AISTATS), "How To Backdoor Federated Learning" |

## The published numbers I check against

FLTrust's Table III(b), MNIST-0.5 (100 clients, 20 malicious, non-IID bias 0.5, a 100-example root dataset, its CNN, 2,000 rounds): testing error rates (for scaling: error / attack success).

| Attack | FedAvg | Krum | Trim-mean | Median | FLTrust |
|---|---|---|---|---|---|
| No attack | 0.04 | 0.10 | 0.06 | 0.06 | 0.05 |
| Label flipping | 0.06 | 0.10 | 0.06 | 0.06 | 0.05 |
| Krum attack | 0.10 | 0.91 | 0.14 | 0.15 | 0.05 |
| Trim attack | 0.28 | 0.10 | 0.23 | 0.43 | 0.06 |
| Scaling | 0.02 / 1.00 | 0.09 / 0.01 | 0.06 / 0.02 | 0.06 / 0.01 | 0.05 / 0.00 |

FLTrust is the best combiner in its own table: its error stays at 0.05-0.06 under every attack. Its adaptive attack (not rebuilt here) gives 0.06.

Source: [Cao et al. 2021](https://arxiv.org/abs/2012.13995).
