# Open problem 6: Calibration when the world shifts

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Test on real handwritten digits, not peer reviewed. **Verdict: not solved; mixed result.**

**Novelty: known.** Turning a running record of past accuracy into a stated confidence is a form of histogram binning, done online, and adapting calibration from feedback is known. My variant adds bands of how odd the input looks. Nothing here is a world first.

## The problem, in the paper's words

Guo, Pleiss, Sun and Weinberger (ICML 2017, arXiv:1706.04599): "modern neural networks, unlike those from a decade ago, are poorly calibrated." Their fix, temperature scaling, is fitted once on clean data. Calibration means that a guess made with 80% confidence is right 80% of the time.

A living being's world does not stay clean. She needs to stay honest about how sure she is while the world changes under her.

## How I try to solve it, in plain words

**She says how sure she is from her memory of how often she was right in moments like this one.** "Moments like this" means two things: how odd the input looks to her, and how sure her network is. This is her remembered fallibility from open problem 4, made precise. She learns each outcome afterwards and updates the record.

## The test

`calibration.py` (Python with numpy and scikit-learn) uses the 1,797 real handwritten 8×8 UCI digits that come with scikit-learn. Larger image sets could not be downloaded here.

- **The network.** A small network is trained on clean digits.
- **The stream.** She then makes 6,000 guesses on held-out digits, in six spells of 1,000:
  1. clean
  2. noisy
  3. shifted one pixel
  4. blurred
  5. noisy with faded contrast
  6. clean again

  After each guess she learns the true label.
- **Workers.**
  - The raw network.
  - Temperature scaling (Guo et al.).
  - Online temperature scaling, refitted every 50 guesses on recent outcomes with a tuned window. This is the standard answer, made to adapt.
  - Hadiya's rule without the oddness bands. This is an ablation: online histogram binning by confidence alone.
  - Hadiya's rule: 4 oddness bands × 5 confidence bands, each a running average with a tuned half-life.
- **Tuning and scoring.** Settings were tuned on seeds 0 to 2. I scored seeds 3 to 22.
- **Measures.**
  - Expected calibration error (ECE, 15 bins).
  - Negative log-likelihood (NLL).
  - Brier score.

  Lower is better for all three.

**Hand check.** For seed 3, accuracy by spell is: clean 0.97, noisy 0.81, shifted 0.40, blurred 0.78, faded 0.63, clean again 0.97. The shift is the hardest change for this network.

The first run, before I tuned the online rival's window and added the ablation, is kept in `results_first_run.txt`.

## Results

**Whole stream (seeds 3 to 22)**

| Worker | ECE | NLL | Brier | ECE against online temperature |
|---|---|---|---|---|
| Raw network | 0.0800 | 0.478 | 0.145 | +0.0599 (se 0.0022) |
| Temperature scaling (Guo et al.) | 0.0864 | 0.494 | 0.147 | +0.0664 (se 0.0045) |
| Online temperature | 0.0201 | **0.370** | **0.124** | |
| Remembered accuracy, no oddness | **0.0086** | 0.400 | 0.131 | −0.0114 (se 0.0011) |
| Hadiya (by oddness and confidence) | 0.0134 | 0.380 | **0.124** | −0.0066 (se 0.0012) |

**ECE in each spell**

| Worker | Clean | Noisy | Shifted | Blurred | Faded | Clean again | Average |
|---|---|---|---|---|---|---|---|
| Temperature scaling | 0.020 | 0.076 | 0.382 | 0.066 | 0.098 | 0.022 | 0.111 |
| Online temperature | 0.016 | 0.031 | 0.068 | 0.083 | 0.039 | 0.017 | **0.042** |
| No oddness | 0.012 | 0.037 | 0.116 | 0.132 | 0.045 | 0.033 | 0.062 |
| Hadiya | 0.015 | 0.039 | 0.107 | **0.040** | 0.060 | 0.026 | 0.048 |

## What it means

1. **Fitting calibration once fails when the world shifts.** Temperature scaling was worse than doing nothing (ECE 0.086 against 0.080). In the shifted spell it said "sure" while being right only 40% of the time.
2. **Learning from outcomes fixes most of it.** Every worker that learned from what happened cut calibration error by about four to ten times.
3. **No single winner.**
   - Over the whole stream, plain remembered accuracy had the lowest ECE.
   - Online temperature had the best NLL, and the best ECE within each spell on average.
   - Hadiya's oddness bands helped where the change was invisible to the network's confidence. In the blurred spell, her error was half that of every other worker.
   - Her oddness bands hurt where they split the evidence too thinly.
4. **What a being should take from this:** keep learning her own honesty from outcomes, always, and never trust a calibration fitted once. Whether to split her memory by how odd things look depends on the kind of change she meets.

## Verdict

**Not solved; mixed result.** Learning calibration from outcomes beats the standard one-time fit by a wide margin under shift. That part is known. My own addition, oddness bands, won in one kind of shift and lost in others.

The field's problem is harder than this test. Real systems often never learn the outcome, and large networks shift in subtler ways.

## What would change my mind

- **For the oddness bands:** a better oddness feeling, such as her unease from open problem 3, wins in most kinds of shift rather than one.
- **Against the whole approach:** a world where outcomes come rarely. Every learning-from-outcome method should then fail, and a different method would be needed.

## Limits

- Small digits and a small network. The ImageNet-scale results in the field may differ.
- Labels came after every guess. In her life, most outcomes are never learned.
- Five workers, chosen by me.

## Run it yourself

```
pip install numpy scikit-learn
python calibration.py > results.txt    # under a minute
```
