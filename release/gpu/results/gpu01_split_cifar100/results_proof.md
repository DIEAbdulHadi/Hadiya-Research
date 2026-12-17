# gpu01: Split-CIFAR-100 forgetting (GPU, Colab T4)

Run on 12 December 2026 in Colab on a free T4 from `release/gpu/gpu01_split_cifar100.ipynb`: 10 tasks of 10 classes, reduced ResNet-18, 2,000-image memory, **3 seeds** (fewer than the 5 used on CPU, so the tests below have little power). One fix was made in Colab: EWC's importance weights were capped because the penalty grew until training broke. Raw numbers: `results.csv` (copied from his Drive folder `DIEHadiya_Research_GPU_results/gpu01_split_cifar100`).

## Class-incremental

| Method | Mean accuracy | 95% CI | Hers minus method | Paired t p |
|---|---|---|---|---|
| Replay | 10.8% | ±1.7 | -1.1 points | 0.034 |
| **Hadiya** | 9.7% | ±0.8 | - | - |
| A-GEM | 5.8% | ±0.9 | +3.9 points | 0.007 |
| Fine-tuning | 5.4% | ±0.7 | +4.3 points | <0.001 |
| EWC (capped) | 2.5% | ±2.2 | +7.2 points | 0.002 |

## Task-incremental

| Method | Mean accuracy | 95% CI | Hers minus method | Paired t p |
|---|---|---|---|---|
| Replay | 52.9% | ±6.9 | -8.3 points | 0.046 |
| **Hadiya** | 44.6% | ±2.1 | - | - |
| A-GEM | 35.2% | ±5.0 | +9.4 points | 0.005 |
| Fine-tuning | 24.1% | ±7.2 | +20.4 points | 0.010 |
| EWC (capped) | 30.6% | ±6.9 | +14.0 points | 0.022 |

## Verdict

**Loss to replay.** At this scale plain replay beats her in both settings; she comes second and beats A-GEM, fine-tuning and EWC. Her CPU win over replay plus EWC on MNIST (benchmark b01) does not carry over to Split-CIFAR-100 with a ResNet. With 3 seeds the gaps should be read with care; a 5-seed rerun is the next step.
