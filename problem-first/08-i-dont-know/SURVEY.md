# Open problem 8, saying "I don't know": where the field stands (read 13 December 2026)

In selective classification a network may refuse to answer. It is judged by how few mistakes it makes among the questions it does answer, at each share of questions answered (coverage), summed up as the area under the risk-coverage curve (AURC).

## The leading methods

| Method | Paper | Idea |
|---|---|---|
| Softmax response | Geifman and El-Yaniv (2017) | answer only when the top class probability is high |
| SelectiveNet | Geifman and El-Yaniv (2019) | a separate head that learns when to refuse |
| Deep Gamblers | Liu et al. (2019) | an extra "abstain" output, trained like a bet |
| Self-Adaptive Training (SAT) | Huang et al. (2020) | an abstain output trained toward the network's own softened predictions |
| SAT + entropy + softmax response | Feng et al. (2023, ICLR, "Towards Better Selective Classification") | train with SAT plus an entropy penalty, but decide with plain softmax response |
| Deep ensembles | Lakshminarayanan et al. (2017) | average several independently trained networks |
| MC dropout | Gal and Ghahramani (2016) | average many passes with dropout on |
| DOCTOR | Granese et al. (2021) | a score from the sum of squared probabilities |

## The published state of the art

Feng et al. (2023), CIFAR-10 with VGG16, selective error (%) at each coverage (5 seeds):

| Coverage | Softmax response | SelectiveNet | Deep Gamblers | SAT | SAT + entropy + softmax response |
|---|---|---|---|---|---|
| 100% | 6.61 | 6.47 | 6.08 | 5.91 | 5.91 |
| 90% | 2.63 | 2.49 | 2.27 | 2.18 | **2.11** |
| 80% | 0.99 | 0.86 | 0.81 | 0.69 | **0.64** |
| 70% | 0.55 | 0.42 | 0.30 | 0.27 | **0.23** |

On ImageNet-100 it reaches 3.90% error at 80% coverage against 5.20% for SAT. Their key finding: the abstain heads help mostly by training a better network, and softmax response is the better way to decide when to refuse. Source: [Feng et al. 2023](https://arxiv.org/pdf/2206.09034v4.pdf).

## What I can test here

CIFAR's download site is blocked from this machine and there is no GPU for VGG16 at 300 epochs. Stage 1 here runs the same methods on Fashion-MNIST with a small CNN, to check whether the published ranking holds; a CIFAR-10 notebook for Colab is the step after.
