# Open problem 19: Model collapse

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation on real handwritten digits, not peer reviewed. **Verdict: not solved; her way lost on accuracy.** Over 12 generations of a web that fills up with models' own output, the classic chain collapsed: its generator kept only 64% of the real digits' spread, and its accuracy fell to 0.907. Two known answers did best: keeping everything ever seen (Gerstgrasser et al. 2024) and filtering with a detector, both 0.960. Her rule, trusting web data only when her family agrees and it looks like what she has lived, kept so little of the web that she scored 0.939 to 0.940, about 2 points behind. Her generator, fitted only to moments she lived, never collapsed (98% of the real spread), but neither does any learner that ignores the web.

**Novelty: known.** Collapse under recursive training (Shumailov et al., Nature 2024), avoiding it by accumulating data (Gerstgrasser et al. 2024), and filtering synthetic data with detectors are all published. Using the source of each item is the idea behind data provenance and watermarking. I found nothing new here.

## The problem, in the paper's words

Shumailov et al. (Nature 2024) showed that "indiscriminate use of model-generated content in training causes irreversible defects in the resulting models, in which tails of the original content distribution disappear". As more of the web is written by models, each new model learns partly from the last. Gerstgrasser et al. (arXiv:2404.01413) showed that collapse is avoided if real data is kept and added to, not replaced. Kazdan et al. (arXiv:2410.16713) study when such mixing helps or hurts.

## How I tried to solve it, in plain words

Every moment she keeps carries where it came from. Moments she lived herself are trusted. A web item, whose maker she cannot know, joins what she learns from only if:
- a family of five of her own classifiers, each trained on a different half of her lived moments, all agree on its label; and
- it is no stranger than the strangest quarter of her own lived moments.

A second version also turned away items that were too ordinary, more typical than half her lived moments, because model output tends to be too typical. Her generator, the part that could feed the next web, learns from lived moments only.

## The test

`collapse.py` (Python, numpy, scikit-learn), on the UCI handwritten digits (8×8 pixels).
- 600 real digits are held out for scoring. Every learner starts with the same 100 real digits.
- Each generation brings 30 new real digits that the learner lived, and 300 web items. The share of web items made by models grows from 30% to 90%. They come from the **public chain**, a sequence of models that each train on the web as it is.
- **Generator:** one Gaussian per digit with a shrunk covariance. **Classifier:** logistic regression.
- **Learners:** replace (this generation's data only); accumulate (everything ever seen); a detector filter (trained on its own real digits against its own generator's samples); lived only; hers (two versions).
- **Scores:** accuracy on held-out real digits; **tstr**, the accuracy of a classifier trained only on 2,000 samples from the learner's generator; **spread**, the generator's within-digit spread relative to the real digits'.
- **Fairness:** every learner's settings were tuned on seeds 0 to 9 and scored on seeds 10 to 39.

## Results

Mean of 30 held-out runs after 12 generations (`results.txt`):

| Learner | Accuracy | tstr | Spread |
|---|---|---|---|
| public chain / replace | 0.907 | 0.905 | 0.64 (collapsed) |
| accumulate | **0.960** | 0.940 | 0.81 |
| detector filter | **0.960** | **0.946** | 0.91 |
| lived only | 0.942 | 0.937 | 0.98 |
| Hadiya v1 | 0.939 | 0.935 | 0.98 |
| Hadiya v2 (also too-ordinary cut) | 0.940 | 0.934 | 0.98 |

Her accuracy against accumulate: −0.022 and −0.020 (standard error 0.002). Against lived only: −0.003 and −0.002.

In the last generation, her first version kept 19 of 300 web items, 6 of them model-made out of 255. Her filter was precise but far too strict: it also threw away almost all of the 45 real web digits.

## What this means

1. **Collapse is real in my test, and the known fixes work.** Training each model only on the last web lost a third of the real spread and 5 points of accuracy. Keeping everything avoided that, as Gerstgrasser et al. found.
2. **Her caution cost her.** Here more data helped even when much of it was model-made, because the labels on model output were mostly right. By trusting almost nothing from the web she learned from little more than her own lived moments.
3. **Where knowing the source matters is in what she makes, not what she learns.** Her generator, fitted only to what she lived, kept the real spread (0.98). The detector's kept 0.91 and accumulate's 0.81. If what Hadiya creates is fed back into the world, it should come from her lived moments.
4. **An after-the-fact split, then tested fresh:** learn labels from everything, and make things only from lived moments. I designed it after seeing the results, so I tested it on 30 new seeds (40 to 69, `fresh_split.py`, `results_fresh_split.txt`). It matched accumulate's accuracy (0.957, because its classifier is the same one) and kept the real spread (0.98 against the detector's 0.92, +0.061, standard error 0.005). But the detector's generator still made better training data for others (tstr +0.009, standard error 0.002). So the split is a trade-off, not a win: her creations stay as varied as the real world, while the detector's are a little more useful to learn from.

## The remaining gap

- The detector filter made the best generator for training others (tstr 0.946). I did not give her a detector.
- Gaussians are simple generators. With deep generators, model output can be far more convincing, and the label noise in it larger.
- Settings at edges: her best strictness and the detector's best leniency were at the ends of their ranges. Widening would move her toward lived only and the detector toward accumulate, so it would not change the verdict.

## What would change my mind

- If model output carried many wrong labels, her strictness might start to pay off. I did not test that.
- If, with deep generators, the detector's generator also kept the real spread, the split would lose its one advantage.

## Limits

8×8 digits, simple Gaussian generators, one web model chain, 12 generations.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 collapse.py      # about 40 s on 4 cores
OMP_NUM_THREADS=1 python3 fresh_split.py   # the split on fresh seeds, about 30 s
```
Without `OMP_NUM_THREADS=1` the parallel workers fight over threads and the run takes over 30 minutes.

## Sources

- Shumailov et al., "AI models collapse when trained on recursively generated data", Nature 631 (2024).
- Gerstgrasser et al., "Is Model Collapse Inevitable? Breaking the Curse of Recursion by Accumulating Real and Synthetic Data", arXiv:2404.01413 (2024).
- Kazdan et al., "Collapse or Thrive? Perils and Promises of Synthetic Data in a Self-Generating World", arXiv:2410.16713 (2024).
