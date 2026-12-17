# Problem 14: Networks that grow like roots

Idea 9 from my list of ten ideas: a network that keeps few connections and rewires them as it learns, the way roots and slime mould keep the tubes that carry flow and grow towards food. The field's versions are dynamic sparse training: SET (Mocanu et al. 2018, Nature Communications) and RigL (Evci et al. 2020, "Rigging the lottery", ICML). Numbers from `results.txt`.

**Verdict on 16 December 2026: a tie, and no rewiring rule beat a sparse network that never rewires.** My root rule 86.58%, SET 86.59%, RigL 86.62%, a fixed random sparse network 86.74%; the full network 89.32%.

## The test

- **Data:** Fashion-MNIST (Xiao, Rasul and Vollgraf 2017): 55,000 training images, 5,000 held out to choose the epoch, the 10,000 test images.
- **Network:** 784-1000-1000-10. The two hidden layers are sparse at SET's Erdos-Renyi density (eps = 20): 85,773 of 1,794,000 weights (4.8%). The output layer is dense.
- **Training, as in SET:** SGD, learning rate 0.01, momentum 0.9, weight decay 0.0002, dropout 0.3, 40 epochs; after each epoch, rewire 30% of each sparse layer's connections.
- **Rules:**
  - Static: a random sparse network that never changes.
  - SET: drop the smallest weights, regrow at random.
  - RigL: drop the smallest weights, regrow where the gradient of the full weight matrix is largest.
  - **Roots (mine, after Physarum):** drop the connections that carried the least flow (running mean of |weight x input|), regrow between the busiest inputs and the neurons with the most error to fix (mean |input| x mean |error|, a cheap guess at the gradient that needs no full gradient).
  - Dense: the full network, for reference.
- **10 seeds;** paired tests over seeds and a bootstrap over test images.

## Results (10 seeds)

| Rule | Test accuracy | Range | Weights | Training time |
|---|---|---|---|---|
| Dense (reference) | **89.32%** | 88.95% to 89.62% | 1,794,000 | 5.5 min |
| Static sparse | 86.74% | 86.43% to 87.10% | 85,773 | 6.0 min |
| RigL | 86.62% | 86.43% to 86.84% | 85,773 | 5.9 min |
| SET | 86.59% | 86.39% to 86.71% | 85,773 | 5.8 min |
| Roots (mine) | 86.58% | 86.40% to 86.76% | 85,773 | 8.1 min |

| Paired difference | Mean | Seeds higher / lower | p (paired t) |
|---|---|---|---|
| Roots - RigL | -0.04 points | 3 / 7 | 0.41 |
| Roots - SET | -0.02 points | 5 / 5 | 0.71 |
| Roots - static | -0.16 points | 2 / 8 | 0.11 |
| RigL - static | -0.13 points | 2 / 8 | 0.21 |
| SET - static | -0.15 points | 3 / 7 | 0.07 |
| Roots - dense | -2.74 points | 0 / 10 | 1.3 × 10^-10 |

## What this shows

- **My root rule equals the field's best rewiring rules here,** without needing the full gradient that RigL computes. That is the only point in its favour, and a small one: it was also slower in my code (8.1 against 5.9 minutes) because it tracks flow on every step.
- **But rewiring itself did not pay** in this setting: no rule beat the fixed sparse network, and all were slightly behind it (not significant). Published gains from rewiring come with longer training (RigL reports them at up to 5 times the usual number of steps) and on larger models; 40 epochs on Fashion-MNIST may be too short for them to show.
- **Sparse at 4.8% of the weights costs 2.6 to 2.7 points** against the full network.
- **Not tested:** longer training, convolutional networks on CIFAR (needs a GPU), and Physarum-style network design (Tero et al. 2010) as a routing problem.

## Every outcome

See `OUTCOMES.md`.
