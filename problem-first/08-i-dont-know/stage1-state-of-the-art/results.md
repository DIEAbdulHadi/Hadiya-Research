# Stage 1: selective classification on Fashion-MNIST

Produced by `python3 report.py`. AURC x 1000 (lower is better) and selective error (%) at each coverage; mean (SD) over 5 test seeds.

| Method | AURC x1000 | Error at 100% | at 95% | at 90% | at 80% | at 70% | AURC against the best |
|---|---|---|---|---|---|---|---|
| Deep ensemble of 3 (Lakshminarayanan et al. 2017) | 8.33 (0.07) | 7.22 | 4.90 | 3.22 | 1.19 | 0.43 | best |
| DOCTOR (Granese et al. 2021) | 9.28 (0.14) | 7.60 | 5.29 | 3.48 | 1.47 | 0.53 | +0.95, p 1.4e-05 |
| SAT + entropy + softmax response (Feng et al. 2023) | 9.28 (0.30) | 7.63 | 5.40 | 3.66 | 1.39 | 0.51 | +0.95, p 0.0022 |
| Softmax response (Geifman and El-Yaniv 2017) | 9.28 (0.16) | 7.60 | 5.27 | 3.48 | 1.46 | 0.53 | +0.95, p 2.6e-05 |
| Deep Gamblers, softmax response (Liu et al. 2019) | 9.29 (0.27) | 7.57 | 5.25 | 3.54 | 1.42 | 0.57 | +0.96, p 0.0019 |
| SAT, softmax response | 9.32 (0.23) | 7.69 | 5.36 | 3.63 | 1.42 | 0.49 | +1.00, p 0.00076 |
| MC dropout, 20 passes (Gal and Ghahramani 2016) | 9.62 (0.18) | 7.76 | 5.38 | 3.62 | 1.55 | 0.58 | +1.29, p 2.1e-05 |
| SAT, its abstain output (Huang et al. 2020) | 10.18 (0.34) | 7.69 | 5.61 | 4.02 | 1.61 | 0.62 | +1.85, p 0.00038 |
| Deep Gamblers, its abstain output | 15.78 (0.41) | 7.57 | 5.76 | 4.70 | 3.19 | 2.10 | +7.45, p 3.3e-06 |