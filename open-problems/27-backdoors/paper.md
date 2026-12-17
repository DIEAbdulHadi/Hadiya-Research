# Open problem 27: Hidden backdoors in training data

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Real handwritten digits, not peer reviewed. **Verdict: partly solved, tied with a known filter.** Two of twenty data sources plant a backdoor: digits with four bright corner pixels, labelled 0. Untreated, the model reads normal digits well (96.1%) but turns 96% of triggered digits into 0s. Her family, trained on digits she lived, read every sample. Dropping the sources whose labels her family rejected far more often than others kept full accuracy (96.1%) and cut the attack to 5.6%. Also leaving out every single sample the whole family rejected (her second version) cut it to 0.4%, at 93.7% accuracy. That ties a known filter that drops samples a model of the trusted digits finds unlikely (0.2%, 94.1%). On 30 fresh runs, her second version scored 94.4% and 0.0%, against 94.2% and 0.2% for the known filter. Spectral signatures also stopped the attack but cost more accuracy (90.4%). Retraining without each source to see whether trusted accuracy rose (data provenance) could not find the attackers, because a backdoor does not hurt normal accuracy.

**Novelty: unsure, probably known.** Filtering training samples with a small trusted set, label-noise filters (confident learning) and data provenance against poisoning (Baracaldo et al. 2017) are all known. Judging a whole source by how often a family trained on lived data rejects its labels is a natural combination that I did not find stated, but I do not claim it.

## The problem, in plain words

A model trained on data from many contributors can be secretly taught a trigger. It works normally until it sees the trigger, then gives the attacker's answer. Because normal accuracy is unharmed, ordinary testing does not reveal it. Backdoor defences are an active research area with many attacks and many partial defences (survey: Li et al., IEEE TNNLS 2022).

## How she solves it, in plain words

She keeps a small set of moments she lived herself and learned from directly. Her family of five learns from different halves of those moments and reads every sample offered to her.
- **A source that keeps giving labels her whole family rejects is not trusted at all.** It is left out entirely.
- **Second version:** any single sample her whole family rejects is left out too.

## The test

`backdoor.py` (Python, numpy, scikit-learn).
- **Data:** UCI digits. 500 are held out for scoring, and 100 are trusted (for her, lived). 1,000 come from 20 sources of 50 each.
- **Attack:** two random sources plant the trigger on 20% to 60% of their non-0 digits and label them 0.
- **Model:** logistic regression.
- **Defences:**
  - none;
  - drop the samples the model fits worst;
  - spectral signatures (Tran et al. 2018), on pixels;
  - data provenance (retrain without each source);
  - the trusted-data label filter;
  - hers, in two versions.
- **Scores:** accuracy on clean held-out digits, and attack success (the share of triggered non-0 digits read as 0).
- **Fairness:** settings tuned on seeds 0 to 9 (accuracy minus attack success), scored on seeds 10 to 39. Rivals' edge settings were widened twice (`results_first_grid.txt`, `results_second_grid.txt`). Her second version was added after the first results, so it was also scored on fresh seeds 40 to 69.

## Results

Mean of 30 held-out runs (`results.txt`):

| Defence | Clean accuracy | Attack success | Poison kept |
|---|---|---|---|
| none | 0.961 | 0.963 | 100% |
| drop worst-fitting samples | 0.895 | 0.801 | 49% |
| data provenance | 0.867 | 0.036 | 2% (by dropping nearly every source) |
| spectral signatures | 0.904 | 0.018 | 1% |
| trusted-data label filter | 0.941 | **0.002** | 1% |
| **Hadiya, sources** | **0.961** | 0.056 | 3% (1.93 of 2 attackers dropped, 0.07 of 18 honest sources) |
| **Hadiya, sources and samples** | 0.937 | **0.004** | 0% |

Fresh seeds 40 to 69: her second version scored 0.944 accuracy and 0.000 attack success. The known filter scored 0.942 and 0.002.

## What this means

1. **A backdoor hides from tests of normal accuracy.** Data provenance, which drops a source only if normal accuracy rises without it, could not see the attackers and ended up dropping almost everything.
2. **A small set of lived, trusted moments is the strongest defence here.** Both the known filter and her family use it, and both cut the attack to almost nothing.
3. **Judging whole sources costs nothing in accuracy.** Her first version dropped the attackers' sources and almost no honest ones, so the model kept all its accuracy. It still let some attack through when an attacker poisoned only a little of its data.
4. **Judging single samples stops the attack, at a small cost.** Her second version and the known filter tied.
5. **For Hadiya as a being:** take lessons from others only when they agree with what she has lived, and stop trusting a source that keeps teaching things her lived moments reject.

## The remaining gap

- A linear model and a visible trigger. Against deep models, triggers can be invisible or "clean-label", where the label looks right, and label filters fail.
- The trusted set must truly be clean.
- Two attackers among twenty; many colluding attackers would shift the median her rule relies on.

## 27b: a clean-label attack

I tried the case I feared most: the attackers send real 0s, every one carrying the trigger, with correct labels (`CLEAN_LABEL=1`, `results_clean_label.txt`). Nothing in the labels gives them away, and indeed no defence dropped them. But the attack itself failed against this linear model. Triggered non-0 digits were read as 0 only 2.2% of the time, the same as with no attack at all. So this test says nothing about her defence. Published clean-label attacks (Turner et al. 2019) add hidden perturbations against deep networks, which I did not build.

## What would change my mind

- If a working clean-label backdoor, against a deep model, got past her family. It likely would, since nothing in the labels gives it away.

## Limits

8×8 digits, logistic regression, one trigger shape, 30 held-out runs plus 30 fresh.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 backdoor.py                 # about 10 minutes on 4 cores
CLEAN_LABEL=1 OMP_NUM_THREADS=1 python3 backdoor.py   # 27b, the clean-label attack
```

## Sources

- Gu, Dolan-Gavitt and Garg, "BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain", 2017.
- Tran, Li and Madry, "Spectral Signatures in Backdoor Attacks", NeurIPS 2018.
- Baracaldo, Chen, Ludwig and Safavi, "Mitigating Poisoning Attacks on Machine Learning Models: A Data Provenance Based Approach", AISec 2017.
- Northcutt, Jiang and Chuang, "Confident Learning: Estimating Uncertainty in Dataset Labels", JAIR 2021.
- Li, Jiang, Li and Xia, "Backdoor Learning: A Survey", IEEE TNNLS 2022.
- Turner, Tsipras and Madry, "Label-Consistent Backdoor Attacks", arXiv:1912.02771 (2019).
