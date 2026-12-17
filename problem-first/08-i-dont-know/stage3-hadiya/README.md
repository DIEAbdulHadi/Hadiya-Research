# Problem 8, saying "I don't know". Stage 3: Hadiya's way, on top of the deep ensemble

**Result: Hadiya's way beats the best method of stages 1 and 2.** On top of the deep ensemble of 3, her rule lowers the area under the risk-coverage curve (AURC x1000, lower is better) from 8.328 to 7.933 on the Fashion-MNIST test set: -0.395 (95% CI -0.469 to -0.320, paired t p = 0.00012), better on all 5 test ensembles. At 90% coverage the error falls from 3.22% to 2.98%; at 80% from 1.19% to 1.09%. Stage 2 tried four ways to beat the ensemble and none did.

## Her way, in plain words

Hadiya answers only from what she lived. When she meets a new image, each member of her family (each of the 3 networks) looks up the 3 moments it lived, among its training images, that sit nearest to the new one in its own features, and asks whether they carry the family's answer. Her confidence is the share of agreeing neighbours, averaged over the family, plus the family's own confidence (the ensemble's top probability). She says "I don't know" first where her lived moments disagree with her answer.

The rule was first tested on its own in `benchmarks/b08_selective/`, where it also beat the deep ensemble. Here it sits on top of the strongest method I have, with the same networks, so the comparison is exact: the same 15 test networks of stages 1 and 2 were retrained from the same seeds (identical outputs, checked to the last digit), and only the refusal score differs.

**Is it new?** Its parts have relatives. Deep k-nearest neighbours (Papernot and McDaniel 2018) and the trust score (Jiang et al. 2018) also ask the training data whether to trust an answer, and the deep ensemble is Lakshminarayanan et al. (2017). Her rule combines them: neighbours asked in every member's own features, measured against the family's answer, and added to the family's confidence. I found no paper that reports this combination beating a deep ensemble on this benchmark, but I do not claim the parts.

**What it costs.** Each network must keep the features of its training images (55,000 x 128 numbers) and search them for every new image. The ensemble alone needs neither.

## How it was chosen (no peeking at the test images)

Validation: the 5,000 held-out training images and two ensembles of 3 (seeds 100 to 105), as in stage 2. The number of neighbours k and the weight w of the family's confidence were chosen there. The first grid (k = 5, 10, 20, 50; w = 0.5, 1, 2, 4) chose its edge (k = 5, w = 0.5), so k = 3 and w = 0.25 were added; the final choice, k = 3 and w = 1, scored 7.289 against 7.784 for the ensemble on validation. Every setting tried beat the ensemble on validation. The test images were used once.

## Test results (5 ensembles of 3; seeds k, k+5, k+10)

| Score | AURC x1000 | Error at 90% coverage | Error at 80% |
|---|---|---|---|
| **Hadiya: lived moments + family confidence (k = 3, w = 1)** | **7.933** (0.087) | **2.98** | **1.09** |
| Deep ensemble of 3 (best in stages 1 and 2) | 8.328 (0.069) | 3.22 | 1.19 |

Per test ensemble: 7.922, 7.944, 8.038, 7.799, 7.963 against 8.262, 8.309, 8.388, 8.268, 8.412. Full tables: [`results.md`](results.md).

## Limits

- Fashion-MNIST and a small CNN on CPU. CIFAR-10 with a large network is the real test and needs a GPU.
- k = 3 is the smallest value tried; smaller is hardly a neighbourhood, so it was not widened further.
- The extra memory and search at test time grow with the training set.

## Run it

```
python3 h3.py          # retrains the 21 networks (about 80 minutes on 4 CPU cores) and keeps each image's 50 nearest training labels
python3 report3.py     # chooses k and w on validation, tests once, writes results.md
```
