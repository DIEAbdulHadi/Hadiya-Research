# Open problem 24: Noticing change when answers come late

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Real handwritten digits, not peer reviewed. **Verdict: not solved by her way; a known method was faster.** When the digits began to turn or blur, her family's growing disagreement noticed after a median of 171 and 538 samples. A known test of the classifier's confidence (black-box shift detection) noticed after 110 and 320. When 3s and 8s swapped their meaning, with the inputs unchanged, nothing that looks only at inputs could notice; only the late answers could, after 568 samples. The best pair was the known test plus the late answers: it caught every turn, blur and swap with no false alarms on held-out runs. A shift in the mix of digits was missed by everyone most of the time.

**Novelty: known.** Watching for disagreement in an ensemble as a sign of drift has been proposed before, and black-box shift detection is Rabanser et al. (2019). My part is only this test.

## The problem, in plain words

A model in use meets a world that changes. Usually the right answers come late or not at all, so it cannot simply count its mistakes. It must notice the change from what it sees. Some changes show in the inputs: new cameras, new handwriting. Some change only the meaning, and those cannot be seen without answers. Rabanser et al. ("Failing Loudly", NeurIPS 2019) found that simple tests on a model's outputs often work best, and the problem of telling harmless shifts from harmful ones is still open.

## How she tried, in plain words

She has a family of five, each of whom learned from a different half of her lived digits. While the world stays as she lived it, they mostly agree. When it changes, they start to disagree more often. She keeps a running test on that rate, so she needs no answers at all.

## The test

`drift.py` (Python with numpy, scipy and scikit-learn).
- A classifier is trained on 800 real digits and reads a stream of 3,000 more. At sample 1,000 the world may change:
  - nothing changes;
  - the digits turn, up to 25 degrees;
  - they blur;
  - 60% of the stream becomes 0s and 1s;
  - 3s and 8s swap their meaning.
- The right answer for each sample arrives 500 samples late.
- **Detectors:**
  - the late answers (Page-Hinkley test on errors);
  - black-box shift detection (Kolmogorov-Smirnov distance between recent and early confidence);
  - hers (Page-Hinkley test on her family's disagreement);
  - hers or the late answers;
  - the known test or the late answers.
- **Fairness:** each detector's alarm level was set on 60 separate unchanged streams so that 5% of them raised an alarm; pairs had their levels raised together. Scored on 30 held-out streams of each kind. A first version set levels on only 10 streams; it is kept in `results_first_calibration.txt` and gave the same order.

## Results

Share of changes caught within 1,500 samples, and median delay in samples (`results.txt`):

| Detector | False alarms | Turn | Blur | Mix of digits | Meaning swap |
|---|---|---|---|---|---|
| late answers | 0.00 | 1.00, 668 | 1.00, 1,014 | 0.10 | 1.00, 568 |
| known confidence test | 0.07 | 1.00, **110** | 1.00, **320** | 0.30 | 0.03 |
| Hadiya (family disagreement) | 0.10 | 1.00, 171 | 1.00, 538 | 0.20 | 0.03 |
| Hadiya or late answers | 0.07 | 1.00, 179 | 1.00, 548 | 0.27 | 1.00, 568 |
| **known test or late answers** | **0.00** | 1.00, **120** | 1.00, **320** | 0.17 | 1.00, 581 |

## What this means

1. **Her family is a slower alarm than the model's own confidence.** When inputs change, the single model's confidence falls before five half-trained members start to disagree. The known test was faster by 60 to 200 samples, with fewer false alarms.
2. **Some changes can only be seen with answers.** When the meaning of a digit swapped and the inputs did not change, every detector that looks only at inputs was blind. Only the late answers caught it. A being must keep checking itself against the truth when the truth arrives, however late.
3. **A change in the mix is hard for everyone.** When the stream became mostly 0s and 1s, which the model already reads well, nothing was harmed and little was noticed. That may be the right outcome: a shift that does no harm need not raise an alarm.
4. **For Hadiya as a being:** watch her own confidence for changes in what she sees, and keep counting her mistakes when the answers come.

## The remaining gap

- One kind of data, one model, five kinds of change. The known test was tuned by its authors on many datasets; my version is a simple one.
- A larger family trained on more varied data might disagree sooner. I did not test sizes.

## What would change my mind

- If, on real data streams with real delays, family disagreement caught harmful shifts that confidence missed.

## Limits

8×8 digits; 30 held-out streams per kind; one delay (500 samples).

## Run it yourself

```
OMP_NUM_THREADS=1 python3 drift.py     # about 1 minute on 4 cores
```

## Sources

- Rabanser, Günnemann and Lipton, "Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift", NeurIPS 2019.
- Gama, Žliobaitė, Bifet, Pechenizkiy and Bouchachia, "A Survey on Concept Drift Adaptation", ACM Computing Surveys 2014.
- Page, "Continuous Inspection Schemes", Biometrika 1954 (the Page-Hinkley test).
