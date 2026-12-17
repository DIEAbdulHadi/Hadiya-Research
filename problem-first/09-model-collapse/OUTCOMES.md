# Problem 9, model collapse: every outcome

| Stage | What | Outcome |
|---|---|---|
| 1 | Replace real data with each generation's samples (5 seeds) | Collapse, as published: test loss 105.8 to 187.9; whole digits lost |
| 1 | Accumulate real and all generated data, fixed compute | Creeps up, as published for fixed compute: 105.8 to 114.0 |
| 1 | Keep real data with the newest generated set | Nearly flat: 105.8 to 107.6; still worse than real only |
| 2 | Unlabelled pool, detector weighting, clip chosen on held-out data (clip 5: 108.73, 20: 108.63, none: 109.59) | **Win** over the unfiltered pool: 108.3 against 113.9 at generation 10, p = 1.9e-06 |
| 2 | Same, generation 1 | **Loss**: 1.28 nats worse than the pool, p = 0.00013 |
| 2 | Against real images only | Still 2.66 nats short (p = 2e-05) |
| 2 | Trusted images alone (1,000) | Far worse: 127.6 |
| 3 | Hadiya's nearness filter on top (quantile chosen on held-out data: 0.5: 112.29, 0.8: 109.82, 0.95: 109.36) | **Tie** at generation 10 (p = 0.78); **slightly worse** over generations 1-10 (+0.07, p = 0.039). It drops rare real images, not fakes |

Limits: MNIST, a small VAE, CPU only, 10 generations, generated images from the model's own past.
