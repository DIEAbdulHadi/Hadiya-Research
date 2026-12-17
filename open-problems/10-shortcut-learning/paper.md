# Open problem 10: Shortcut learning

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Test on real handwritten digits, not peer reviewed. **Verdict: not solved.** She edges Just Train Twice, the best method that is not told the groups, by 2 to 3 points of worst-group accuracy (about 2 standard errors). Group DRO, which is told each image's group, stays 4 to 5 points ahead of her. Every method still loses 20 to 30 points when the shortcut points the wrong way.

**Novelty: known.** Upweighting a model's own mistakes is Just Train Twice (Liu et al., ICML 2021). Using disagreement among varied models to find where a shortcut misleads has also been studied (for example "diversify and disambiguate" methods). I did not re-read those papers for this test. What is mine is the test of her family and her sleep together, on real digits, against JTT and Group DRO at equal tuning.

## The problem, in the paper's words

Geirhos et al. (2020, *Nature Machine Intelligence*, arXiv:2004.07780) describe networks that learn "decision rules that perform well on standard benchmarks but fail to transfer". A network learns the easiest clue that works in training, such as a background, instead of the thing itself. When the clue changes, it fails.

The standard answers:
1. **Group DRO** (Sagawa et al., ICLR 2020): train so the worst group does well. It needs to be told which training examples belong to which group.
2. **Just Train Twice** (Liu et al., ICML 2021): train once, then train again with the first model's mistakes counted more. It needs no group labels.

## How I solve it, in plain words

1. **A diverse family** (research 008b): three networks, each seeing a different random 70% of what she sees. A shortcut that one member leans on, another may not see at all.
2. **Sleep on her mistakes**: she lives a while, then remembers the moments her family got wrong or disagreed on, and replays them more often as she learns again.

## The test

`shortcut.py` (Python with numpy and scikit-learn) uses the 1,797 UCI handwritten digits.

- Every image gets a **mark**: 10 extra inputs, one of them lit. In training, the mark names the right digit 95% of the time (99% in a harder version) and a wrong digit otherwise. The mark is much easier to learn than the digit.
- At test time the mark is random. **Worst-group accuracy** is the lower of two scores: on images whose mark agrees with the digit, and on images whose mark disagrees.
- 1,000 training images, 300 for tuning, 497 for testing. Every method's settings were tuned on worst-group accuracy of the tuning images, seeds 0 to 9, and scored on held-out seeds 10 to 39. Ranges were widened wherever a chosen setting sat at an edge (`results_first_grid.txt` is the narrower first grid).

## Results

Worst-group accuracy on test images (paired differences against JTT over 30 seeds):

| Worker | Mark agrees 95% in training | Mark agrees 99% |
|---|---|---|
| Plain training | 0.784 | 0.674 |
| Her diverse family alone | 0.792 | 0.682 |
| Just Train Twice | 0.788 | 0.670 |
| **Hadiya: family + sleep on her mistakes** | **0.807** (+0.019, se 0.009) | **0.703** (+0.033, se 0.014) |
| Group DRO (told the groups) | 0.861 (+0.074, se 0.005) | 0.733 (+0.063, se 0.008) |

When the mark agrees, every method scores 99 to 100%. Average accuracy follows the same order: 0.901 for her and 0.927 for Group DRO at 95%.

Group DRO's best setting is the smallest step I tried. At that size its weights stay at balancing the two groups equally, which is itself a known strong method, so a smaller step would change nothing.

## What this means

1. **The shortcut is real on real data.** Plain training loses 22 points when the mark disagrees, and 33 points when it agreed 99% of the time in training.
2. **JTT did not help at this size.** With only 1,000 images, a network soon fits its training mistakes, so the first model leaves little to upweight.
3. **Her family plus sleep helped a little.** Neither part alone gave much. Together they found more of the misleading moments than one network's mistakes did.
4. **Knowing the groups still wins.** Without being told which moments are the misleading kind, she closes a quarter to a half of the gap between JTT and Group DRO.

## The remaining gap

- 20 to 30 points are still lost on images whose mark disagrees.
- She needs a tuning set with group labels to choose her settings, as JTT and the field's benchmarks do. Without that, no method here knows how hard to push.
- These are tiny images with one planted shortcut. Real shortcuts are many and unnamed.

## What would change my mind

- **A larger family or longer sleep** that closes the gap to Group DRO without group labels would make this a partial solution.
- **JTT at its published scale** (larger data, early-stopped first model) beating her here would show my small test favoured her.

## Limits

- Real digits, but a planted shortcut. Small networks and 1,000 training images.
- Her family has three times the weights of one network. The family alone, at the same size, shows that size by itself gave less than 1 point.

## Run it yourself

```
pip install numpy scikit-learn
python shortcut.py > results.txt    # about 7 minutes on 4 cores
```

## Sources

Geirhos et al. was opened and quoted. The Group DRO and JTT papers are cited from their known titles and venues; I did not reopen them for this test.


- Geirhos et al. 2020, "Shortcut learning in deep neural networks", arXiv:2004.07780
- Sagawa, Koh, Hashimoto, Liang, "Distributionally Robust Neural Networks for Group Shifts", ICLR 2020 (Group DRO)
- Liu et al., "Just Train Twice: Improving Group Robustness without Training Group Information", ICML 2021
