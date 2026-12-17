# How strong machine-learning papers are built, and the rules I write mine by

Written 13 December 2026 after reading the structure of three leading papers in continual learning: Buzzega et al. (2020, NeurIPS, DER++), Arani et al. (2022, ICLR, CLS-ER) and Kumar et al. (2023, L2 Init). arXiv's PDF downloads are blocked from this machine, so the papers were read through a web reader; the notes below describe their structure, not their wording.

## 1. The shape they share

| Part | DER++ (2020) | CLS-ER (2022) | L2 Init (2023) | What it does |
|---|---|---|---|---|
| Title | names the method and the claim ("a Strong, Simple Baseline") | names the idea | names the method's effect | one line a reader can repeat |
| Abstract | ~8 sentences: field, gap, setting, approach, method, evidence, extra finding, code link | same pattern | problem defined, method, intuition, result | the whole paper in 150-250 words |
| 1 Introduction | problem, why it matters, the gap (a table of which methods meet which practical rules), contributions in prose | contributions in prose | evidence of the problem, prior fixes grouped, gap, "our main contribution is..." | why this paper should exist |
| 2 Related work | grouped by family, each paragraph ends on the limitation that motivates the paper | grouped | 2.1 settings, 2.2 causes, 2.3 fixes | places the work, honestly |
| 3 Method | formal setup, equations, boxed algorithms, a subsection relating it to earlier methods | theory, method, formulation | one equation, contrasted with plain L2 | what exactly was done |
| 4 Experiments | protocol (networks, augmentation, hyperparameter search on a 10% validation split, budgets), results by setting, a new benchmark | setup, then evaluation | protocol and metric definitions, problems, baselines, selection on 3 seeds then 10 new seeds | evidence |
| 5 Analysis | separate measurements for each claim (flatness, calibration, buffer, run time) | flatness, task bias, calibration, ablation of one vs two memories | inside the network, ablations, width | why it works, not only that it works |
| Conclusion / limitations | conclusion; limits stated inline; broader impact paragraph | conclusion only | conclusion with limits and future work | what holds and what does not |
| Appendix | justification of every table mark, extra results, full hyperparameter grids and chosen values | settings, algorithms, hyperparameters, extra results | compute, problem parameters, chosen hyperparameters, extra studies | everything needed to rerun |

**Tables:** mean ± standard deviation over 10 runs (DER++, CLS-ER) or curves over 10 seeds (L2 Init); a lower bound (fine-tuning) and an upper bound (joint training) in every main table; "-" where a method could not be run, with the reason in the text.

## 2. What they do well, and I copy

1. **One clear claim per paper**, repeated in the title, abstract, introduction and conclusion.
2. **A fair protocol written before the results**: the same network, budget and augmentation for every method; settings chosen on validation data only; the number of runs stated.
3. **Bounds in every table**, so a reader sees how much of the gap is closed.
4. **Analysis that tests the explanation**, not only the score.
5. **Everything needed to rerun**: chosen settings, search ranges, compute, code.

## 3. What they leave out, and I add

1. **A limitations section of its own.** Two of the three papers have none. Mine always will.
2. **Paired significance tests and confidence intervals**, not only mean ± SD.
3. **Reproduced baselines checked against their own papers' numbers**, with every mismatch reported.
4. **Negative results** (ideas that did not work), so others do not repeat them.
5. **Every number traceable** to a results file and a command.

## 4. Rules for my papers

- **Author:** Dudekula Abdul Hadi (DIEAbdulHadi). Before submitting anywhere, read that venue's current author guidelines and follow every disclosure and formatting rule it sets.
- **No number by memory.** Every number in the text is copied from a results file by a script and checked again before release (`check_numbers.py` in each paper folder).
- **Honest scope.** Small benchmarks are called small. A finding that rests on MNIST is not claimed for CIFAR or ImageNet.
- **Novelty stated plainly**: "new", "known parts, new combination", or "known". With a search note for each.
- **Format:** Markdown that converts to LaTeX with pandoc, in the order of section 1, with a references list in one consistent style.
