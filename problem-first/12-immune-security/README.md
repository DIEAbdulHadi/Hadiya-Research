# Problem 12: An immune system for security, on real network attacks

Idea 8 from my list of ten ideas, and the security half of Hadiya's immune theory (`research/009`, dieabdulhadi.online q/31): an innate sense of what is not self, plus learned memory of past attacks. Tested on two public intrusion data sets. Numbers from `results.txt`.

**Verdict on 16 December 2026: no gain. Learned memory alone is the best or tied; adding an innate detector does not help reliably and raised false alarms on the second data set; negative selection, the classic artificial-immune detector, is the weakest innate detector on both.**

## Result in one paragraph

On NSL-KDD's official test set (22,544 records, 12,833 attacks, 3,750 of them of 17 kinds never seen in training), with thresholds set for 1% false alarms on held-out normal training records, learned memory (a random forest) caught 83.47% of attacks, the best innate detector (distance to the nearest normal record) 82.23%, and negative selection 56.32% after I fixed its first version (7.03%). Layering memory with an innate detector chosen on validation gave 84.52% in one run and 82.02% in the other, depending on which innate detector validation picked; it helped on known kinds and hurt on new kinds. So I fixed the most promising layer in advance (memory + nearest normal record) and tested it on a second data set, UNSW-NB15 (175,341 test records): memory alone 84.40%, the layer 83.82% (-0.58 points, ahead on only 2 of 10 seeds) with more false alarms (3.35% against 1.02%). **The hypothesis failed on the data it had not seen.**

## The test

- **Self and memory.** Self = 20,000 normal training records per seed. Memory = a random forest (200 trees) trained on self plus all training attacks.
- **Innate detectors (trained on self only):** negative selection (real-valued detectors with variable size, after Forrest et al. 1994 and Ji and Dasgupta 2004), k nearest neighbours, LOF, Isolation Forest, one-class SVM, PCA reconstruction, an autoencoder.
- **Layer:** each score turned into "how unusual for self" (its rank among 5,000 held-out normal records), combined by max or mean.
- **Tuning (NSL-KDD):** a validation set with 30% of the training attack kinds held out as stand-ins for new attacks. Thresholds: 1% false alarms on 5,000 held-out normal training records.
- **Confirmation (UNSW-NB15):** no tuning at all; every setting copied from NSL-KDD (1 nearest neighbour, negative selection rs 0.02 and sigma 0.3, layer by max). The UNSW-NB15 copy I could reach has no attack-kind column, so it tests attack against normal only.
- **10 seeds** each; paired differences over test records with a bootstrap 95% interval.

## Results

NSL-KDD (means over 10 seeds; caught at 1% false alarms on held-out normal training records):

| Detector | Caught, all | Known kinds | New kinds | False alarms on test normals | AUROC |
|---|---|---|---|---|---|
| Memory (random forest) | **83.47%** | 85.32% | **78.97%** | 7.48% | **0.965** |
| Layer, innate chosen on validation (run 1) | 84.52% | 89.09% | 73.46% | 8.07% | 0.957 |
| Layer, innate chosen on validation (run 2) | 82.02% | 86.36% | 71.51% | 7.02% | 0.959 |
| Nearest normal record (k = 1) | 82.23% | 84.08% | 77.76% | 8.43% | 0.951 |
| One-class SVM | 63.99% | 71.10% | 46.78% | 6.72% | 0.882 |
| Autoencoder | 59.89% | 62.21% | 54.27% | 1.17% | 0.963 |
| Isolation Forest | 56.70% | 61.58% | 44.86% | 1.43% | 0.948 |
| Negative selection, fixed (run 2) | 56.32% | 58.83% | 50.25% | 3.44% | 0.708 |
| LOF | 45.89% | 55.08% | 23.63% | 8.83% | 0.870 |
| PCA reconstruction | 32.79% | 30.41% | 38.54% | 0.78% | 0.961 |
| Negative selection, first version (run 1) | 7.03% | 7.00% | 7.09% | 2.35% | 0.162 |

Run 1 and run 2 differ only in negative selection (first version: detectors placed only near self; fixed version: half of them anywhere in the feature space). That change also changed which innate detector the validation step picked for the layer, which is why the layer moved from +1.06 to -1.45 points against memory.

Test normals raise 7% to 8% false alarms although thresholds were set for 1% on training normals: NSL-KDD's test normal traffic differs from its training normal traffic, which every detector here suffers from.

UNSW-NB15, settings fixed in advance (10 seeds):

| Detector | Caught | False alarms on test normals | AUROC |
|---|---|---|---|
| Memory (random forest) | **84.40%** | **1.02%** | **0.985** |
| Layer: memory + nearest normal record | 83.82% | 3.35% | 0.951 |
| Layer: memory + negative selection | 83.07% | 2.92% | 0.965 |
| Nearest normal record | 70.86% | 5.57% | 0.856 |
| Negative selection | 48.79% | 3.06% | 0.702 |
| Isolation Forest | 15.35% | 2.65% | 0.737 |

Paired: layer (memory + nearest record) minus memory, caught -0.58 points (95% CI -0.65 to -0.51), ahead on 2 of 10 seeds, false alarms +2.33 points. Negative selection minus nearest record: -22.07 points.

## What this shows

- **Learned memory is the immune part that works** on both data sets, including on attack kinds it never saw (78.97% of NSL-KDD's new kinds).
- **An innate "not self" detector added on top does not pay** at a fixed false-alarm budget: it spends the budget on unusual normal traffic. On NSL-KDD it helped known kinds and hurt new kinds; on UNSW-NB15 it lowered catches and tripled false alarms.
- **Negative selection is the weakest innate detector,** as Stibor, Mohr, Timmis and Eckert (2005, "Is negative selection appropriate for anomaly detection?", GECCO) argued: in many dimensions its detectors cannot cover the space well. The plain distance to the nearest normal record beat it by 26 points (NSL-KDD) and 22 points (UNSW-NB15).
- **Not tested:** the fever (a short-lived caution after each caught attack). Both data sets come without a usable order in time (NSL-KDD records are shuffled; the UNSW-NB15 partitions here have no time stamps). It needs a timed trace, such as the full UNSW-NB15 or CIC-IDS2017 flows, next.
- **Limits:** both data sets are old and have known labelling problems; one random-forest memory; thresholds from training normals only.
