# Open problem 7: Adversarial examples

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Test on real handwritten digits, not peer reviewed. **Verdict: partly solved in my test.** Harm was halved against the standard answer at a moderate attack budget. Nothing held at a large budget.

**Novelty: known.** Ensembles, diversity among the members of an ensemble, and refusing to answer when unsure have all been studied as defences against adversarial examples. I did not re-read those papers for this test, so I cite no details. What is mine is the combination that follows from her immune system and her self, and an attack that knows the whole defence.

## The problem, in the papers' words

Szegedy and colleagues (arXiv:1312.6199) showed: "We can cause the network to misclassify an image by applying a certain imperceptible perturbation." Years later, RobustBench (arXiv:2010.09670) wrote: "we are still lacking a systematic understanding of the progress on adversarial robustness."

The strongest standard answer is adversarial training with projected gradient descent (Madry et al., 2018). Many proposed defences only hid their gradients and then fell to attacks built for them. So **every defence here is attacked with full knowledge of how it works.**

## How I solve it, in plain words

Three things she already has:

1. **A diverse family** (from research 008b: copies of different families do not share one flaw). Three networks of different kinds vote: one sees raw pixels, one sees a coarse view, one is wider. A trick that fools one kind may not fool the others.
2. **Nightly rehearsal.** Each night she trains on attacks made against herself. This is adversarial training, which is known.
3. **Refusal** (from her immune system, research 009). If her family disagrees, she does not answer. Harm is a wrong answer she gives.

## The test

`adversarial.py` (Python with numpy and scikit-learn) uses the 1,797 UCI handwritten 8×8 digits with pixels between 0 and 1.

**The attack**
- Projected gradient descent: 20 steps, 2 random starts.
- Each pixel may move by at most eps (0.05, 0.1 or 0.2).
- It attacks the whole defence: the summed votes of all family members.
- It passes gradients straight through the coarse view, so the coarse member cannot hide its gradients.
- Against refusal, it also tries to push every member toward the same wrong digit, and keeps whichever attack hurt more for each digit.
- A second check uses a stronger attack: 50 steps and 5 random starts.

**Fairness**
- A control of three networks of the same family, with the same rehearsal and refusal, separates diversity from mere size.
- There were 5 seeds, each with a new split and new networks.

## Results

Each cell is **right / harm / refused**, the shares of test digits.

| Defence | eps 0 | eps 0.05 | eps 0.1 | eps 0.2 |
|---|---|---|---|---|
| Standard network | 0.972 / 0.028 / 0 | 0.838 / 0.162 / 0 | 0.516 / 0.484 / 0 | 0.004 / 0.996 / 0 |
| **Adversarial training (Madry et al.)** | 0.975 / 0.025 / 0 | 0.922 / 0.078 / 0 | 0.745 / **0.255** / 0 | 0.107 / 0.893 / 0 |
| 3 same-family nets + rehearsal | 0.979 / 0.021 / 0 | 0.932 / 0.068 / 0 | 0.781 / 0.219 / 0 | 0.129 / 0.871 / 0 |
| 3 same-family + rehearsal + refusal | 0.969 / 0.011 / 0.020 | 0.932 / 0.052 / 0.017 | 0.778 / 0.184 / 0.038 | 0.123 / 0.841 / 0.036 |
| Diverse family vote | 0.976 / 0.024 / 0 | 0.881 / 0.119 / 0 | 0.636 / 0.364 / 0 | 0.006 / 0.994 / 0 |
| Diverse family, refuses if split | 0.961 / 0.013 / 0.026 | 0.881 / 0.065 / 0.054 | 0.636 / 0.231 / 0.133 | 0.006 / 0.979 / 0.016 |
| Family + rehearsal | 0.981 / 0.019 / 0 | 0.947 / 0.053 / 0 | 0.819 / 0.181 / 0 | 0.048 / 0.952 / 0 |
| **Family + rehearsal + refusal (Hadiya)** | 0.967 / **0.010** / 0.023 | 0.944 / **0.031** / 0.025 | 0.819 / **0.130** / 0.051 | 0.047 / 0.878 / 0.074 |

**Harm at eps 0.1, against adversarial training (paired, 5 seeds)**
- Hadiya (family + rehearsal + refusal): **−0.125 (se 0.009)**
- Same-family trio + rehearsal + refusal: −0.071 (se 0.008)
- Diverse against same family, both with rehearsal and refusal: −0.054 (se 0.006)

**Stronger attack** (50 steps, 5 starts, eps 0.1, seeds 0 to 2)
- Adversarial training: 0.738 / 0.262 / 0
- Hadiya: 0.812 / 0.131 / 0.058

The result held.

## What it means

1. **Her harm under attack was half the standard answer's.** At eps 0.1, she gave a wrong answer to 13% of attacked digits. Adversarial training gave one to 26%. A stronger attack did not change this.
2. **Diversity mattered, not just size.** Three networks of the same family, rehearsed and refusing in the same way, cut harm less. The diverse family cut it 5 points further. This is the same lesson as in research 008b about keys: copies that share a family share a flaw.
3. **The price was small.** She refused 2.3% of clean digits and 5% of attacked ones. With no attack, she gave fewer wrong answers than any other defence (1.0%).
4. **Diversity alone, without rehearsal, was worse than adversarial training.** A plain vote of different families gave 36% harm at eps 0.1. Diversity needs rehearsal.
5. **Nothing holds at a large budget.** At eps 0.2, every defence failed: 84% to 100% harm. On 8×8 digits, a change of 0.2 per pixel can genuinely redraw a digit, so part of this failure is not a failure at all.

## Verdict

**Partly solved in my test.** A being that votes with a diverse family, rehearses attacks on herself each night and refuses when her family disagrees cut harm in half compared with adversarial training at a moderate attack budget. It also survived a stronger attack.

**The remaining gap:**
- Large budgets beat every defence.
- These are small images and small networks.
- The field's open problem is robustness at ImageNet scale against every attack, and this test does not reach it.
- Gradient-free check done (section 7b below): an attack that never uses gradients finds no more than PGD, so the defence does not merely hide its gradients.

## 7b. A gradient-free check

A defence that only hides its gradients falls to an attack that never uses them. `gradient_free.py` attacks every defence through its answers alone: a random search in the style of the Square Attack (Andriushchenko et al. 2020, arXiv:1912.00049), 1,000 queries per digit at eps 0.1, aimed at making all her family members agree on the same wrong digit. The attacker then keeps, per digit, whichever attack worked.

| Defence | PGD | Search | Worst of both |
|---|---|---|---|
| Adversarial training (Madry et al.) | 0.255 | 0.244 | 0.261 |
| 3 same-family + rehearsal + refusal | 0.184 | 0.188 | 0.195 |
| Hadiya: family + rehearsal + refusal | 0.130 | 0.137 | **0.139** |

The search finds about as much harm as PGD and no more, so her result does not come from hidden gradients. Worst-case harm against adversarial training: −0.122 (se 0.008).

## What would change my mind

- **A stronger gradient-free attack** (more queries, or a transfer attack from other networks) that brings her harm at eps 0.1 back to the standard answer's level. A search of 1,000 queries did not.
- **A same-family ensemble** that matches the diverse family when trained with more steps.

## Limits

- Real but tiny images (8×8), 1,300 training digits, small networks.
- Three families, chosen by me.
- She has about 3.7 times the weights of a single network. The same-family control has the same size.

## Run it yourself

```
pip install numpy scikit-learn
python adversarial.py > results.txt    # about 2 minutes
python gradient_free.py > results_gradient_free.txt    # about 2 minutes
```

The first run, before I added the same-family control and fixed how harm and refusal were counted against the strongest attack per digit, is kept in `results_first_run.txt`.
