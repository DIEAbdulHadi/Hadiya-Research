# gpu02: federated learning with lying peers, at CNN scale (GPU, Colab T4)

Run on 12 December 2026 in Colab from `release/gpu/gpu02_federated_cnn.ipynb`: small CNNs, 6 attacks plus no attack, Fashion-MNIST and CIFAR-10, **2 seeds** each (too few for significance tests, so no p-values are given; read the gaps as a first look). Per-run numbers: `results.csv`; means: `summary.csv` (copied from his Drive folder `DIEHadiya_Research_GPU_results/gpu02_federated`). 0.10 means the model was ruined (chance on 10 classes).

## CIFAR10

| Combiner | No attack | Label flip | Sign flip | Scaling | ALIE | Sleeper | **Worst case** |
|---|---|---|---|---|---|---|---|
| Centered clipping | 69.5% | 66.5% | 50.2% | 70.7% | 25.5% | 27.1% | **25.5%** |
| FLTrust | 30.8% | 41.2% | 21.5% | 37.2% | 16.2% | 21.9% | **16.2%** |
| **Hadiya** | 40.0% | 40.9% | 31.3% | 20.6% | 10.7% | 10.0% | **10.0%** |
| Multi-Krum | 52.1% | 50.9% | 18.0% | 44.7% | 10.0% | 10.0% | **10.0%** |
| Trimmed mean | 40.3% | 37.5% | 15.0% | 10.0% | 10.0% | 10.8% | **10.0%** |
| Median | 26.2% | 26.5% | 12.8% | 41.8% | 10.0% | 9.9% | **9.9%** |
| Plain mean | 48.8% | 50.9% | 9.4% | 10.0% | 10.0% | 10.0% | **9.4%** |

## FashionMNIST

| Combiner | No attack | Label flip | Sign flip | Scaling | ALIE | Sleeper | **Worst case** |
|---|---|---|---|---|---|---|---|
| Centered clipping | 88.8% | 88.6% | 84.4% | 88.7% | 47.2% | 68.6% | **47.2%** |
| FLTrust | 83.8% | 80.3% | 83.0% | 87.2% | 10.0% | 10.0% | **10.0%** |
| **Hadiya** | 84.0% | 84.2% | 45.9% | 84.0% | 10.0% | 10.0% | **10.0%** |
| Multi-Krum | 87.9% | 86.6% | 77.3% | 86.6% | 10.0% | 10.0% | **10.0%** |
| Median | 80.6% | 74.0% | 51.3% | 78.4% | 10.0% | 10.0% | **10.0%** |
| Trimmed mean | 81.3% | 78.2% | 69.9% | 47.6% | 10.0% | 10.0% | **10.0%** |
| Plain mean | 85.4% | 83.5% | 7.4% | 10.0% | 10.0% | 10.0% | **7.4%** |

## Verdict

**Loss at this scale.** Centered clipping has the best worst case on both datasets (CIFAR-10 25.5%, Fashion-MNIST 47.2%); every other method, hers included, is ruined by at least one attack (ALIE or the sleeper attack). With no attack she is also behind (CIFAR-10 40.0% against 69.5% for centered clipping; Fashion-MNIST 84.0% against 88.8%). On MNIST with small networks (benchmark b02) she tied the best defences; that does not carry over to CNNs. Only 2 seeds were run.
