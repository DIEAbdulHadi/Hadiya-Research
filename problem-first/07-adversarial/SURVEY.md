# Open problem 7, adversarial examples: where the field stands (read 13 December 2026)

A small change to an image, invisible or nearly so to a person, can make a network answer wrongly with high confidence. On MNIST the standard test lets an attacker move every pixel by at most 0.3 (on a 0 to 1 scale).

## The leading defences

| Defence | Paper | Idea |
|---|---|---|
| PGD adversarial training | Madry et al. (2018, ICLR) | train on the worst image that projected gradient descent can find within the budget |
| TRADES | Zhang et al. (2019, ICML) | train for clean accuracy, plus a penalty (weight beta) on how much the prediction changes under attack |

Both remain the baselines that newer defences are measured against; RobustBench (Croce et al. 2021) keeps the standard leaderboards, and AutoAttack (Croce and Hein 2020) is the standard evaluation.

## Published numbers on MNIST, eps = 0.3

- Madry et al. (2018): a larger CNN trained with 40-step PGD; 98.8% clean accuracy and about 89% under their strongest white-box PGD attack.
- Zhang et al. (2019): TRADES with beta = 6 on a small CNN; 99.48% clean and 96.07% under a 40-step attack.

These come from long training (tens of epochs) with 40-step attacks. This machine cannot afford that for 5 seeds, so stage 1 runs both defences in a short, equal setting and checks the direction of the published findings: both defences turn near-zero robustness into substantial robustness, and TRADES trades clean accuracy for robustness through beta.
