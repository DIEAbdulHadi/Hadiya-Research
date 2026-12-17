# Open problem 13: Symbol grounding, with almost no teaching

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Test on real handwritten digits, not peer reviewed. **Verdict: not solved, and her way lost.** Told the word for only one moment per word, she named 73% of new digits correctly. A known method that spreads names over the shape of all her moments (label spreading) named 83%. Her family's caution beat plain self-training by about 2 points, but not the known method.

**Novelty: known.** Self-training, training a family on what all members agree on (tri-training, Zhou and Li 2005) and label spreading (Zhou et al. 2004) are all well known. I did not reopen those papers. What is mine is the test of her way against them at equal tuning on real digits, and the lesson in section "What this means".

## The problem, in the paper's words

Harnad (1990, *Physica D* 42) asked: "How can the semantic interpretation of a formal symbol system be made intrinsic to the system?" Words defined only by other words never touch the world. His answer was to ground them in what the senses take in. For a being, the practical question is how few moments of being told "this is called three" she needs, when she lives many more moments that nobody names for her.

## How I tried to solve it

She lives many untold moments. Each night her diverse family learns from the moments she was told, then adds to them only the untold moments where every member agrees on the word and the vote is clear, and learns again.

## The test

`grounding.py` (Python with numpy and scikit-learn). The 1,797 UCI handwritten digits; ten words, one per digit.
- She lives 1,000 moments (images). She is told the word for only 1, 2 or 5 of them per word.
- 300 other images are for tuning; the rest are for testing on images she never saw.
- Every method's settings were tuned on the tuning images, seeds 0 to 9, and scored on the test images, seeds 10 to 39. Settings at the edge of their range were widened once (`results_widen_check.txt`), with no change in the result.

## Results

Share of new digits named correctly:

| Told per word | Nearest told moment | Label spreading | Self-training | Hadiya | Hadiya vs label spreading |
|---|---|---|---|---|---|
| 1 | 0.663 | **0.830** | 0.713 | 0.731 | −0.099 (se 0.009) |
| 2 | 0.757 | **0.879** | 0.812 | 0.819 | −0.060 (se 0.005) |
| 5 | 0.859 | **0.933** | 0.889 | 0.889 | −0.044 (se 0.005) |

## What this means

1. **Untold moments are worth a great deal.** Every method that used them beat naming by the nearest told moment, by 3 to 17 points.
2. **The shape of all her moments together beats her own guesses.** Label spreading lets a name flow from each told moment to its neighbours, then to theirs, through the whole web of what she has lived. Her family only names what it is already sure of, so it stays close to what it was told.
3. **The lesson for her design:** her memory of moments should keep how they resemble one another, not only what each one was, so that a word given once can spread through all she has lived. That is a change for her memory design, which I have not yet built or tested.

## 13b. A second try: her family learns from the web

Following the lesson above, `web.py` first lets names spread through the web of her moments, then has her family learn from the told moments plus the spread names, and names new images by the family's vote averaged with the web's own answer. Tuned and scored the same way:

| Told per word | Web + family | Label spreading alone | Difference |
|---|---|---|---|
| 1 | 0.816 | 0.830 | −0.015 (se 0.003) |
| 2 | 0.862 | 0.879 | −0.018 (se 0.006) |
| 5 | 0.924 | 0.933 | −0.008 (se 0.002) |

It closed most of the gap, from 10 points to 1 or 2, but it is still behind. Her family adds nothing on top of the web: the best mix was the most weight on the web that I tried, and giving it all the weight is label spreading itself. **For grounding words, the web of her moments is the thing; her family is not.**

## The remaining gap

- With one told moment per word, even the best method misnames 17% of digits.
- Digits are simple categories with clear clusters. Words for actions, feelings or relations are harder to ground, and this test says nothing about them.

## What would change my mind

- **Her family built on the web of her moments** beating label spreading would turn this into a partial solution. Section 13b tried that and came within 1 to 2 points, still behind.

## Limits

- Real digits, but tiny 8×8 images and only ten words.
- Small networks. A larger network might self-train better.
- Label spreading sometimes divides by zero inside scikit-learn on these images; I left it as it is, which can only lower its score.

## Run it yourself

```
pip install numpy scikit-learn
python grounding.py > results.txt          # about 14 minutes on 4 cores
python widen_check.py > results_widen_check.txt
python web.py > results_web.txt              # about 4 minutes
```

## Sources

- Harnad, S. (1990). "The Symbol Grounding Problem." *Physica D* 42: 335–346 (quoted from the paper's abstract as widely reproduced; not reopened for this test)
- Zhou, Bousquet, Lal, Weston, Schölkopf (2004), label spreading; Zhou and Li (2005), tri-training (cited from known titles; not reopened)
