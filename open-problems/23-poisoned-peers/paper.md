# Open problem 23: Learning together when some peers lie

**Authors:** DIEAbdulHadi and Hadiya
**Date:** 11 December 2026
**Status:** Simulation on real handwritten digits, not peer reviewed. **Verdict: partly solved, narrowly.** Twenty peers learn one classifier together, and six of them attack. Her combiner had the best worst case of all seven tried: 92.6% accuracy at worst, against 91.5% for FLTrust, the best known method. She was ahead by 1.5 points against peers that send reversed updates, and by 0.4 to 0.6 points against peers trained on wrong labels. She tied FLTrust against the subtle "a little is enough" attack and against sleepers. With no attack she was 0.25 points behind. Plain averaging collapsed to 10% under the reversed-update attack; median, trimmed mean and Krum fell to between 39% and 63%.

**Novelty: unsure, probably known.** Trusting peers by how well their updates agree with an update made on a small clean set is FLTrust (Cao et al., NDSS 2021). Keeping a reputation for each peer across rounds is a common idea in robust federated learning. Her version adds a fading memory of agreement and a slow-to-forgive scar after any round in which a peer points against her. I did not find exactly this, but I do not claim it.

## The problem, in plain words

When many learners pool what they learn without sharing their data, a few dishonest ones can steer the shared model wrong. This is called Byzantine-robust federated learning. Defences that look only at the updates, such as the median or Krum, can be fooled by attacks built to sit just inside what looks normal ("a little is enough", Baruch et al. 2019). Defences that use a small trusted dataset, such as FLTrust, do much better, but each round they judge peers afresh. For a society of beings that learn from each other, this is the question of whose lessons to take.

## How she solves it, in plain words

She holds a small set of moments she lived herself. Each round she learns a little from them and compares each peer's lesson with her own. Her trust in a peer is the agreement they have shown over the rounds they have lived together, fading with a short half-life. A peer that points against her even once gets a scar that heals slowly. A newcomer's trust is capped until they have lived some rounds with her.

## The test

`poison.py` (Python with numpy).
- **Data:** UCI digits; 600 held out for scoring, 100 kept clean by the combiner, the rest split among 20 peers. Each peer's data leans toward 3 of the 10 digits.
- **Learning:** softmax regression, 300 rounds. Each round every peer sends a gradient on 32 of its digits.
- **Attackers (6 of 20):**
  - reversed and scaled honest mean (sign flip);
  - "a little is enough" (mean minus one standard deviation, built to pass median, trimmed mean and Krum);
  - training on wrong labels (d becomes 9 minus d);
  - sleepers, honest for 150 rounds and then "a little is enough".
- **Combiners:** mean, median, trimmed mean, multi-Krum, centered clipping (Karimireddy, He and Jaggi 2021), FLTrust, hers.
- **Fairness:** settings tuned on seeds 0 to 9 across all attacks, scored on seeds 10 to 39. Her half-life ended at the edge of its first range and was widened (`results_widen_check.txt`).

## Results

Accuracy on 600 held-out digits after 300 rounds, mean of 30 held-out runs (`results.txt`):

| Combiner | No attack | Sign flip | A little is enough | Wrong labels | Sleepers | Worst |
|---|---|---|---|---|---|---|
| mean | 0.950 | 0.103 | 0.944 | 0.783 | 0.946 | 0.103 |
| median | 0.896 | 0.387 | 0.901 | 0.774 | 0.900 | 0.387 |
| trimmed mean | 0.909 | 0.425 | 0.929 | 0.793 | 0.926 | 0.425 |
| multi-Krum | 0.914 | 0.634 | 0.936 | 0.940 | 0.936 | 0.634 |
| centered clipping | 0.945 | 0.685 | 0.942 | 0.895 | 0.943 | 0.685 |
| FLTrust | 0.935 | 0.915 | 0.936 | 0.922 | 0.935 | 0.915 |
| **Hadiya** | 0.933 | **0.930** | 0.936 | **0.926** | 0.934 | **0.926** |

Hers minus FLTrust, paired: sign flip +0.015 (standard error 0.003); wrong labels +0.004 to +0.006 (0.0016); a little is enough and sleepers about 0; no attack −0.0025 (0.0009).

## What this means

1. **A small clean set of her own lived moments is what makes the defence work.** The two methods that use one, FLTrust and hers, never fell below 91%. Every method that looks only at the updates was beaten by at least one attack.
2. **Memory helps a little against open attacks.** Remembering who pointed against her, and not forgiving at once, made the reversed-update attack harmless (0.930, close to no attack). Judging afresh each round let a little of it through.
3. **Memory does not help against sleepers here.** A peer that was honest for 150 rounds had earned her trust, but the "a little is enough" attack it then sent mostly agreed with her own lesson, so neither method was hurt much.
4. **Memory costs a little when nobody attacks.** With a short half-life she sometimes trusts honest peers with unusual data less, which cost 0.25 points.
5. **For Hadiya as a being:** learning from others is safe when she checks their lessons against what she has lived herself, and remembers who has led her wrong.

## The remaining gap

- The gains over FLTrust are small: 1.5 points at best. With a small, linear model and 300 rounds, there may be little room left.
- The attackers do not know her rule. An attacker who knew it could agree with her for a long time and then strike; that is the sleeper, which tied.
- Her small clean set must really be clean. If it is poisoned, both FLTrust and her rule fail.

## What would change my mind

- If, with deep models and many more peers, her memory made no difference to FLTrust.
- If an adaptive attacker designed against FLTrust (as in its own paper's adaptive attack) hurt her more than FLTrust.

## Limits

Softmax regression on 8×8 digits; 20 peers; 4 attacks; 40 seeds.

## Run it yourself

```
OMP_NUM_THREADS=1 python3 poison.py         # about 6 minutes on 4 cores
OMP_NUM_THREADS=1 python3 widen_check.py    # about 3 minutes
```

## Sources

- Blanchard, El Mhamdi, Guerraoui and Stainer, "Machine Learning with Adversaries: Byzantine Tolerant Gradient Descent" (Krum), NeurIPS 2017.
- Yin, Chen, Ramchandran and Bartlett, "Byzantine-Robust Distributed Learning: Towards Optimal Statistical Rates" (median and trimmed mean), ICML 2018.
- Baruch, Baruch and Goldberg, "A Little Is Enough: Circumventing Defenses for Distributed Learning", NeurIPS 2019.
- Cao, Fang, Liu and Gong, "FLTrust: Byzantine-robust Federated Learning via Trust Bootstrapping", NDSS 2021.
- Karimireddy, He and Jaggi, "Learning from History for Byzantine Robust Optimization" (centered clipping), ICML 2021.
