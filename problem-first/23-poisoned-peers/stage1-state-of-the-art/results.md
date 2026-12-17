# Problem 23, stage 1: results

Produced by `python3 report.py`. Seed 0, test error on the 10,000 MNIST test images after 2,000 rounds; learning rate 0.1 chosen on 5,000 held-out images (FedAvg, no attack: 0.01: 0.0622, 0.03: 0.0288, 0.1: 0.0188).

| Attack | FedAvg | Krum | Trim-mean | Median | FLTrust |
|---|---|---|---|---|---|
| No attack, mine | 0.0197 | 0.0616 | 0.0569 | 0.0368 | 0.0185 |
| No attack, paper | 0.04 | 0.10 | 0.06 | 0.06 | 0.05 |
| Label flipping, mine | 0.0183 | 0.0536 | 0.0508 | 0.0377 | 0.0177 |
| Label flipping, paper | 0.06 | 0.10 | 0.06 | 0.06 | 0.05 |
| Krum attack, mine | 0.0161 | 0.9108 | 0.0721 | 0.1223 | 0.0307 |
| Krum attack, paper | 0.10 | 0.91 | 0.14 | 0.15 | 0.05 |
| Trim attack, mine | 0.1823 | 0.0540 | 0.0905 | 0.2451 | 0.0296 |
| Trim attack, paper | 0.28 | 0.10 | 0.23 | 0.43 | 0.06 |
| Scaling (error / attack success), mine | 0.9020 / 1.00 | 0.0558 / 0.00 | 0.0430 / 0.01 | 0.0443 / 0.01 | 0.0187 / 0.00 |
| Scaling (error / attack success), paper | 0.02 / 1.00 | 0.09 / 0.01 | 0.06 / 0.02 | 0.06 / 0.01 | 0.05 / 0.00 |